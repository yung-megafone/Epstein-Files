#!/usr/bin/env python3
"""Check swarm health (seeders/leechers) of every torrent in data/ via public tracker scrapes.

    python3 scripts/swarm_health.py          # scrape, update data/swarm.json if health changed
    python3 scripts/swarm_health.py --force  # always rewrite data/swarm.json

Covers magnets and .torrent files in data/datasets/*.toml and data/collections.toml, and magnets
in data/resources.toml. Each torrent is scraped on several public UDP trackers (BEP 15) and the
highest count any one tracker reports is kept. Counts are not summed, because the same peers
announce to several trackers.

The numbers are a lower bound: peers that only use DHT are invisible to trackers.

To keep the history quiet, data/swarm.json is only rewritten when a torrent's health level
changes (none / low / healthy), the set of torrents changes, or the stored numbers are more
than STALE_DAYS old. If no tracker answers at all, nothing is written and the exit code is 1.
Standard library only; Python 3.11+.
"""
from __future__ import annotations

import importlib.util
import json
import random
import socket
import struct
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "swarm.json"
TRACKERS = [
    ("tracker.opentrackr.org", 1337),
    ("open.stealth.si", 80),
    ("tracker.torrent.eu.org", 451),
    ("open.demonii.com", 1337),
    ("exodus.desync.com", 6969),
    ("explodie.org", 6969),
]
STALE_DAYS = 7
CHUNK = 70          # BEP 15 allows about 74 info-hashes per scrape packet
TIMEOUT = 8
RETRIES = 2


def load_build():
    spec = importlib.util.spec_from_file_location("build", ROOT / "scripts" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def torrents() -> dict[str, str]:
    """infohash -> human label, for every torrent the index knows about."""
    b = load_build()
    datasets, collections = b.load()
    resources = b.load_resources()
    if b.errors:
        sys.exit("data/ has errors; run scripts/build.py --check first:\n  " + "\n  ".join(b.errors))
    found: dict[str, str] = {}
    for d in datasets:
        for s in d["sources"]:
            if h := b.infohash(s):
                found.setdefault(h, f"{d['title']}: {s['name']}")
    for c in collections:
        for s in c["sources"]:
            if h := b.infohash(s):
                found.setdefault(h, f"{c['title']}: {s['name']}")
    for r in resources:
        if h := b.infohash(r):
            found.setdefault(h, f"Resource: {r['name']}")
    return found


def _recv(sock: socket.socket, expect_action: int, tid: int) -> bytes:
    data = sock.recv(65536)
    action, rtid = struct.unpack(">II", data[:8])
    if rtid != tid:
        raise ValueError("transaction id mismatch")
    if action == 3:
        raise ValueError(f"tracker error: {data[8:].decode('utf-8', 'replace')}")
    if action != expect_action:
        raise ValueError(f"unexpected action {action}")
    return data


def scrape(host: str, port: int, hashes: list[str]) -> dict[str, tuple[int, int, int]]:
    """Return {infohash: (seeders, completed, leechers)} from one UDP tracker."""
    addr = (socket.gethostbyname(host), port)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(TIMEOUT)
        tid = random.getrandbits(32)
        sock.sendto(struct.pack(">QII", 0x41727101980, 0, tid), addr)
        conn_id = struct.unpack(">Q", _recv(sock, 0, tid)[8:16])[0]
        out = {}
        for i in range(0, len(hashes), CHUNK):
            chunk = hashes[i:i + CHUNK]
            tid = random.getrandbits(32)
            sock.sendto(struct.pack(">QII", conn_id, 2, tid) + b"".join(bytes.fromhex(h) for h in chunk), addr)
            data = _recv(sock, 2, tid)
            if len(data) < 8 + 12 * len(chunk):
                raise ValueError("short scrape response")
            for n, h in enumerate(chunk):
                out[h] = struct.unpack(">III", data[8 + 12 * n:20 + 12 * n])
        return out


def main() -> int:
    force = "--force" in sys.argv[1:]
    build = load_build()
    known = torrents()
    hashes = sorted(known)
    print(f"{len(hashes)} torrents to check")

    best: dict[str, dict] = {h: {"seeders": 0, "leechers": 0, "completed": 0, "trackers": 0} for h in hashes}
    answered = []
    for host, port in TRACKERS:
        for attempt in range(RETRIES):
            try:
                res = scrape(host, port, hashes)
                break
            except (OSError, ValueError) as e:
                res, why = None, e
        if res is None:
            print(f"  {host}:{port} failed: {why}")
            continue
        answered.append(f"udp://{host}:{port}")
        print(f"  {host}:{port} ok")
        for h, (se, co, le) in res.items():
            b = best[h]
            b["seeders"], b["leechers"], b["completed"] = max(b["seeders"], se), max(b["leechers"], le), max(b["completed"], co)
            b["trackers"] += 1
    if not answered:
        print("No tracker answered; nothing written.", file=sys.stderr)
        return 1

    today = date.today().isoformat()
    for h, b in best.items():
        b["health"] = build.health(b["seeders"])
        b["label"] = known[h]
        print(f"  {b['seeders']:5d} seeders {b['leechers']:4d} leechers  {b['health']:<8} {known[h]}")

    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    old_t = old.get("torrents", {})
    reasons = []
    if set(old_t) != set(best):
        reasons.append("set of torrents changed")
    changed = [known[h] for h in best if h in old_t and old_t[h].get("health") != best[h]["health"]]
    if changed:
        reasons.append("health changed: " + "; ".join(changed))
    if old.get("checked") and (date.fromisoformat(today) - date.fromisoformat(old["checked"])).days >= STALE_DAYS:
        reasons.append(f"numbers older than {STALE_DAYS} days")
    if force:
        reasons.append("--force")
    if not reasons:
        print("Health unchanged and numbers are recent; data/swarm.json left as is.")
        return 0

    OUT.write_text(json.dumps({
        "checked": today,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "method": "UDP tracker scrape (BEP 15); highest count reported by any one tracker. DHT-only peers are not counted.",
        "trackers": answered,
        "torrents": best,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({', '.join(reasons)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
