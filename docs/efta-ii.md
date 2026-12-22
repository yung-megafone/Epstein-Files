# Epstein Files Transparency Act II: tracking

[← Back to the index](../README.md)

## Current status (as of December 18, 2026)

**There is no EFTA II corpus.** No files have been released under a second act, and this repository has nothing to index for one.

**H.R. 185 is law.** It passed the House on December 1 and the Senate on December 2, 2026, was presented to the President on December 4, and was vetoed on December 16. Congress overrode the veto on December 17: the House voted 415–5 and the Senate 98–1. A public law number has not been assigned yet. The act creates enforcement rights over the original act and **sets no date for any public release**. Until the DOJ actually publishes new or less-redacted material, everything indexed here comes from the original release: [Data Sets 1–12](../README.md#data-sets).

Anything circulating now that claims to be "EFTA II files" is unverified. Please don't submit it as such. If you have it, [open a source issue](https://github.com/yung-megafone/Epstein-Files/issues/new?template=new-source.yml) with full provenance and it will be checked like any other submission.

## Bill status

<!-- BEGIN:bill-status -->
*Generated from [`data/legislation/efta-ii.toml`](../data/legislation/efta-ii.toml). Checked 2026-12-22.*

| Bill | Stage | Presented | Enacted | Public law | Public release |
|---|---|---|---|---|---|
| H.R. 185 (119th Congress) | **Enacted** | 2026-12-04 | 2026-12-17 | 119-164 | none |

Amends the original act (Public Law 119-38) to add court enforcement. Victims and state attorneys general can sue over unlawful withholding or redaction. A Member of Congress can sue if the DOJ does not give them unredacted access within 7 calendar days of a written request, or does not remedy or justify an alleged violation within 30 calendar days of written notice. The act also bars common-law privileges as grounds for withholding. **It sets no date for any public release of files.**

| Date | Action | Source |
|---|---|---|
| 2026-12-01 | **Passed House.** On motion to suspend the rules and pass, as amended: passed 419–4 (10 not voting), Roll Call 333. | [official record](https://clerk.house.gov/Votes/2026333) |
| 2026-12-02 | **Passed Senate.** Passed by unanimous consent, without amendment: "The bill (H.R. 185) was ordered to a third reading, was read the third time, and passed." Congressional Record S5902. | [official record](https://www.govinfo.gov/content/pkg/CREC-2026-12-02/pdf/CREC-2026-12-02-pt1-PgS5902-2.pdf) |
| 2026-12-03 | **Senate message received in House.** 10:16 AM: "The House received a message from the Senate. The Senate passed S. 1433, S. 1552, S. 2357, S. 5463, and H.R. 185." | [official record](https://clerk.house.gov/Home/ViewFloorActions) |
| 2026-12-04 | **Presented to President.** H.R. 185 was presented to the President. | [official record](https://www.congress.gov/bill/119th-congress/house-bill/185/all-actions) |
| 2026-12-16 | **Vetoed by President.** "Vetoed by President." 11:38 PM, House floor: "the veto message would be printed as a House Document (119-216)"; further consideration postponed to December 17. | [official record](https://www.govinfo.gov/bulkdata/BILLSTATUS/119/hr/BILLSTATUS-119hr185.xml) |
| 2026-12-17 | **House overrides veto.** Passage, objections of the President to the contrary notwithstanding (2/3 required): passed 415–5 (12 not voting), Roll Call 379, 10:47 AM. | [official record](https://clerk.house.gov/Votes/2026379) |
| 2026-12-17 | **Senate overrides veto; becomes law.** On overriding the veto: 98–1 (1 not voting), Senate Vote 316, 1:15 PM. Result: "Veto Overridden". Public law number not yet assigned. | [official record](https://www.senate.gov/legislative/LIS/roll_call_votes/vote1192/vote_119_2_00316.htm) |
| 2026-12-17 | **Became Public Law 119-164.** Congress.gov recorded H.R. 185 as Public Law No: 119-164, following the completed veto override. Enactment changes legislative status only; it is not a file release. | [official record](https://www.congress.gov/bill/119th-congress/house-bill/185/all-actions) |

Related records:

- [H.R. 185 as passed by the House (text)](https://www.govinfo.gov/content/pkg/BILLS-119hr185eh/html/BILLS-119hr185eh.htm)
- [Veto message (White House, Dec 16, 2026)](https://www.whitehouse.gov/briefings-statements/2026/12/congressional-bill-h-r-185-vetoed/)
- [H.R. 185 as introduced: unrelated "Responsible Legislating Act" (Jan 3, 2025)](https://www.govinfo.gov/content/pkg/BILLS-119hr185ih/html/BILLS-119hr185ih.htm)
- [H.R. 9694: separate bill with the same title, introduced July 15, 2026 (not tracked here)](https://www.govinfo.gov/app/details/BILLS-119hr9694ih)
- [Original Epstein Files Transparency Act: H.R. 4405, Public Law 119-38, approved Nov 19, 2025](https://www.govinfo.gov/app/details/PLAW-119publ38)
- [Congress.gov action history](https://www.congress.gov/bill/119th-congress/house-bill/185/all-actions)
<!-- END:bill-status -->

To refresh the official action history, run `CONGRESS_API_KEY=... python3 scripts/refresh_bill.py` (free key from [api.congress.gov](https://api.congress.gov/sign-up/)). It stores raw actions in `data/legislation/` and flags possible milestones. Update `efta-ii.toml` by hand once a milestone is confirmed in an official record.

This page will be updated when that status changes. Changes to this section are recorded in the [archival record](../notes/archives/README.md#timeline-of-availability).

## What we would track

A second release could change the corpus in three ways. Each one is recorded differently.

| Change | Example | How it is recorded |
|---|---|---|
| **New material** | A new data set, or new files added to the DOJ site | A new `data/datasets/dsNN.toml` (Data Set 13 onward, following the DOJ's own numbering), with the release named in its `summary` |
| **Redactions removed or reduced** | A document already in Data Sets 1–12 is reissued with fewer redactions | Kept **alongside** the earlier copy and never in place of it. Recorded in the existing data set's notes and in the [archival record](../notes/archives/README.md#redaction-divergence-notes), with both hashes |
| **Files withdrawn or replaced** | A file disappears from the DOJ site, or is replaced with a more heavily redacted version | Noted on the data set page. Existing copies stay listed, consistent with the append-only policy |

The [canonical rules](../notes/archives/README.md#archival-philosophy) still apply. The original DOJ structure is preserved, original zip hashes are kept, and the least-redacted verified copy of each file is preserved. A less-redacted reissue does not erase the earlier version, because comparing the two is part of the record.

## How to help prepare

- **Keep seeding Data Sets 1–12.** If documents are reissued, the current copies are the baseline for comparison, so they need to stay available.
- **Hash what you hold.** A per-file SHA256 list of an existing data set, compared against the listed archive hashes, is what lets anyone show that a reissued file actually differs from the original. Attach lists to a source issue.
- **Watch the official source.** New releases would most likely appear at <https://www.justice.gov/epstein>. Save a snapshot of the page (for example via the [Wayback Machine](https://web.archive.org/save)) when anything changes, and report it with the date and time you saw it.
- **Report with provenance.** For any new or reissued file, include the exact URL, when you downloaded it, and its SHA256. For a reissued document, include its EFTA number so it can be matched against the earlier copy.
