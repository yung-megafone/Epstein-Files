# data/

The source of truth for the index. `datasets/*.md` and the table in the root `README.md` are generated from these files:

```bash
python3 scripts/build.py          # regenerate
python3 scripts/build.py --check  # validate only (this runs in CI)
```

Needs Python 3.11+ and nothing else.

## Adding a source

Append a block to the right `datasets/dsNN.toml`:

```toml
[[sources]]
kind = "torrent"                # torrent | archive-org | mirror | doj | viewer
name = "@someone's reconstructed Data Set 9"   # unique within the file; also becomes the link anchor
magnet = "magnet:?xt=urn:btih:..."
sha256 = "..."                  # optional, 64 hex chars
size = "181.3 GB"               # optional
credit = "someone"              # optional
notes = "One-line note."        # optional, markdown
```

Then run `python3 scripts/build.py` and commit both the `.toml` and the regenerated pages.

## Field reference

**Data set** (top of each file)

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Number, unique |
| `title` | yes | |
| `size` | yes | As advertised |
| `status` | yes | `available` · `partial` · `missing` |
| `status_note` | | Short qualifier shown next to status, e.g. `~99.9% reconstructed` |
| `summary` | | One paragraph at the top of the page |
| `notes` | | Markdown, shown under *Notes* |
| `references` | | List of `{ label, url }`, usually issue links |

**Source** (`[[sources]]`)

| Field | Required | Notes |
|---|---|---|
| `kind` | yes | `torrent` · `archive-org` · `mirror` · `doj` · `viewer` (browse/view individual files; never used as a quick download) |
| `name` | yes | |
| `url` / `magnet` / `torrent_file` | at least one | `url` must be https. `torrent_file` is a repo path; its infohash is checked against `magnet`. |
| `state` | | `active` (default) · `deprecated` (link dead or worse) · `historical` (superseded, kept for the record) |
| `recommended` | | `true` on at most one source per data set; it's used for the README quick links |
| `sha256`, `size`, `credit`, `notes` | | |
| `details` | | Long markdown, shown collapsed under *Contributor notes* |

Sources are listed recommended first, then active, deprecated and historical. Nothing gets deleted: mark it `historical` instead. That keeps the append-only promise of the [archival record](../notes/archives/README.md).

`collections.toml` holds bundles that span several data sets, with the same source fields.

`legislation/efta-ii.toml` tracks the legislative status of the Epstein Files Transparency Act II (H.R. 185, 119th Congress) and is rendered into [`docs/efta-ii.md`](../docs/efta-ii.md). It is status only: it never creates a data set, and `public_release_date` stays unset until the DOJ publishes. `python3 scripts/refresh_bill.py` (needs `CONGRESS_API_KEY`) appends the official Congress.gov actions to `legislation/hr185-119.actions.json`. Milestones are promoted into the TOML by hand once confirmed.

`resources.toml` lists third-party search sites, OCR text, tools and related archives, and is rendered into [`docs/resources.md`](../docs/resources.md). Each entry needs `category` (`search` · `ocr` · `tools` · `community` · `archives`), `name`, `url` or `magnet`, and `checked` (the date the link was last confirmed). Dead entries get `state = "offline"` instead of being deleted.

## Automated updates

Two scheduled workflows keep generated data current. They run on `main` only, and commit as `github-actions[bot]`.

| Workflow | Schedule | What it does |
|---|---|---|
| [`swarm-health.yml`](../.github/workflows/swarm-health.yml) | daily | Runs `scripts/swarm_health.py`. It scrapes public trackers for every torrent in `data/` and writes `swarm.json` (seeders, leechers, health). The file is only rewritten when a torrent's health level changes (none / low / healthy, low being under 5 seeders) or the numbers are a week old, so it doesn't commit every day. The counts are the highest any one tracker reports; DHT-only peers are not counted. |
| [`bill-status.yml`](../.github/workflows/bill-status.yml) | every 6 hours | Runs `scripts/refresh_bill.py` and commits new official actions to `legislation/hr185-119.actions.json`. If a new action looks like a milestone (presented, signed, vetoed, became law), it opens an issue so a person can confirm it and update `efta-ii.toml`. It needs a repository secret named `CONGRESS_API_KEY` (free from [api.congress.gov](https://api.congress.gov/sign-up/)), and skips cleanly without one. |

Both can also be run by hand from the Actions tab (*Run workflow*).
