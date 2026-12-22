#!/usr/bin/env python3
"""Pull the official action history for the bill in data/legislation/efta-ii.toml.

    CONGRESS_API_KEY=... python3 scripts/refresh_bill.py

Get a free key at https://api.congress.gov/sign-up/. The key is read from the environment
only and is never written to disk or printed.

Actions are merged into data/legislation/<type><number>-<congress>.actions.json:
- every field the API supplies is kept (actionDate, actionTime, text, type, actionCode, sourceSystem)
- nothing is ever removed, so a failed or partial refresh cannot erase history
- identical actions are stored once, distinct actions on the same date are all kept
- the retrieval time is stored separately from the action dates

This script does not change the status in efta-ii.toml. When it reports a milestone
(presentment, signature, veto, enactment), confirm it against the official record and
then update the TOML by hand. No standard-library dependencies beyond Python 3.11+.
"""
from __future__ import annotations

import json
import os
import random
import re
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BILL = ROOT / "data" / "legislation" / "efta-ii.toml"
API = "https://api.congress.gov/v3"
MILESTONES = ("presented to president", "signed by president", "became public law",
              "became law without signature", "vetoed", "veto message", "pocket veto",
              "passed over veto", "override")
FIELDS = ("actionDate", "actionTime", "text", "type", "actionCode", "sourceSystem")
TIMEOUT = 30                              # seconds per request
RETRIES = 3                               # total attempts per request
BACKOFF = 3                               # base seconds; grows 3, 6, 12 ... with jitter
RETRY_STATUS = {429, 500, 502, 503, 504}  # transient; anything else (403, 404 ...) fails fast


def _backoff(attempt: int) -> float:
    """Exponential delay with jitter, growing with each attempt."""
    return BACKOFF * (2 ** (attempt - 1)) + random.uniform(0, 1)


def _retry_after(e: urllib.error.HTTPError) -> float | None:
    v = e.headers.get("Retry-After") if e.headers else None
    return float(v) if v and v.isdigit() else None


def fetch(url: str, key: str) -> dict:
    sep = "&" if "?" in url else "?"
    req = urllib.request.Request(f"{url}{sep}api_key={urllib.parse.quote(key)}",
                                 headers={"Accept": "application/json", "User-Agent": "epstein-files-index"})
    for attempt in range(1, RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            # Only 429 / 5xx are transient. A 403 (bad key), 404, etc. is a real
            # problem that retrying cannot fix, so surface it immediately.
            if e.code not in RETRY_STATUS or attempt == RETRIES:
                raise
            delay = _retry_after(e) or _backoff(attempt)
            print(f"::warning::Congress.gov returned HTTP {e.code}; "
                  f"retrying in {delay:.0f}s ({attempt}/{RETRIES - 1})", file=sys.stderr)
        except (urllib.error.URLError, TimeoutError) as e:
            # Connection reset, DNS hiccup, or read timeout: transient.
            if attempt == RETRIES:
                raise
            delay = _backoff(attempt)
            reason = getattr(e, "reason", e)
            print(f"::warning::Congress.gov request failed ({reason}); "
                  f"retrying in {delay:.0f}s ({attempt}/{RETRIES - 1})", file=sys.stderr)
        time.sleep(delay)
    raise RuntimeError("unreachable")  # pragma: no cover


def identity(a: dict) -> str:
    return json.dumps({k: a.get(k) for k in FIELDS}, sort_keys=True)


# Volatile citation suffixes Congress.gov appends to an action days after the fact,
# e.g. " (consideration: CR H8032-8040)". Stripping them keeps a milestone's signature
# stable so the same event, re-cited, is not mistaken for a brand-new milestone.
_CITATION = re.compile(r"\s*\((?:consideration|text|cr|roll)\b[^)]*\)", re.IGNORECASE)


def is_milestone(a: dict) -> bool:
    return any(m in (a.get("text") or "").lower() for m in MILESTONES)


def milestone_key(a: dict) -> str:
    """Citation-insensitive signature for a milestone action: same date and same
    text, ignoring an added CR citation and regardless of which source system
    reported it (actionCode is empty or duplicated on exactly these entries, so it
    is not usable as the key)."""
    text = " ".join(_CITATION.sub("", (a.get("text") or "").lower()).split())
    return f"{a.get('actionDate', '')}|{text}"


def main() -> int:
    key = os.environ.get("CONGRESS_API_KEY")
    if not key:
        print("Set CONGRESS_API_KEY (free at https://api.congress.gov/sign-up/).", file=sys.stderr)
        return 2
    bill = tomllib.loads(BILL.read_text(encoding="utf-8"))
    path = f"bill/{bill['congress']}/{bill['type']}/{bill['number']}/actions"
    source_url = f"{API}/{path}?format=json"
    out = BILL.parent / f"{bill['type']}{bill['number']}-{bill['congress']}.actions.json"

    fetched: list[dict] = []
    url: str | None = f"{source_url}&limit=250"
    try:
        while url:
            page = fetch(url, key)
            fetched += page.get("actions", [])
            url = (page.get("pagination") or {}).get("next")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        # Do not write anything: a failed refresh must not touch stored history.
        msg = str(e).replace(key, "***")
        print(f"Refresh failed, nothing written: {msg}", file=sys.stderr)
        return 1

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    store = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"actions": []}
    # Milestones we have already surfaced as an issue, keyed so a re-cited action is
    # not raised a second time. Seed from history on the first run after this field
    # was added, so milestones reported before the upgrade are not re-raised either.
    if "milestones_reported" not in store:
        store["milestones_reported"] = sorted(milestone_key(a) for a in store["actions"] if is_milestone(a))
    reported = set(store["milestones_reported"])

    seen = {identity(a) for a in store["actions"]}
    new = []
    for a in fetched:
        rec = {k: a[k] for k in FIELDS if a.get(k) is not None}
        if identity(rec) not in seen:
            seen.add(identity(rec))
            rec["firstSeen"] = now
            store["actions"].append(rec)
            new.append(rec)
    store["actions"].sort(key=lambda a: (a.get("actionDate", ""), a.get("actionTime", "")))

    # A new milestone action is worth an issue only if no equivalent one has been
    # reported before (same date and citation-stripped text).
    hits = []
    for a in new:
        if is_milestone(a) and milestone_key(a) not in reported:
            reported.add(milestone_key(a))
            hits.append(a)
    store["milestones_reported"] = sorted(reported)

    store.update(bill=f"{bill['congress']}/{bill['type']}/{bill['number']}", source=source_url,
                 retrieved_at=now, fetched_count=len(fetched))
    out.write_text(json.dumps(store, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"{len(fetched)} actions fetched, {len(new)} new, {len(store['actions'])} stored -> {out.relative_to(ROOT)}")
    for a in new:
        print(f"  + {a.get('actionDate')} {a.get('text', '')[:110]}")
    if hits:
        print("\nPossible milestones. Confirm against the official record, then update efta-ii.toml by hand:")
        for a in hits:
            print(f"  ! {a.get('actionDate')} {a.get('text')}")
    # In CI, the workflow reads this file to open an issue for a human to confirm.
    if hits and os.environ.get("MILESTONES_OUT"):
        Path(os.environ["MILESTONES_OUT"]).write_text(
            "".join(f"- **{a.get('actionDate')}**: {a.get('text')}\n" for a in hits), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
