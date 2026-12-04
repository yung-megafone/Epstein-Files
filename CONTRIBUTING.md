# Contributing

This repository exists because people stepped in and helped without being asked. Here's how to help in a way that moves the project forward.

## Submit a source

Found a mirror, torrent, Internet Archive item, less-redacted copy, or recovered files?
**[Open a source submission](https://github.com/yung-megafone/Epstein-Files/issues/new?template=new-source.yml)**. The form asks for everything needed to list it.

Comfortable with git? Send a pull request instead: add the source to `data/datasets/dsNN.toml` and run `python3 scripts/build.py` ([details](data/README.md)).

## Seed

If you download anything over BitTorrent, leave your client open and seed as long as you reasonably can. Even low upload speeds stabilize the swarm. Preservation only works if files stay available after the initial attention fades.

## Verify hashes

Hash what you download ([how](docs/download-guide.md#verify-your-download)) and compare it to the data set page. Report matches *and* mismatches in an issue. Convergence across independent downloads is how trust is established.

## Help recover Data Set 9

Data Set 9 is the only data set known to be incomplete at the source. If you have missing PDFs or NATIVEs (images, audio, video), partial archives, or copies pulled before the DOJ cutoffs, open an issue with file names, hashes, original URLs, and how and when you got them. Filenames alone can unblock recovery. Progress is tracked in [#4](https://github.com/yung-megafone/Epstein-Files/issues/4).

## Structure, OCR, metadata, tooling

Also valuable: OCR and text extraction, manifest and index reconstruction, deduplication, and validators or analyzers. Work done outside GitHub is welcome too. Open an issue and share your findings.

## Other public releases

The project isn't limited to EFTA. Previously released FOIA material, court records and exhibits, archived DOJ or PACER documents, and public releases that are now removed or hard to find are all in scope.

**Only publicly released material. No leaks, no hacking, no illicit content.**

## How not to help

- Don't submit speculation without sources.
- Don't request or upload illegal material.
- Don't submit private data or leaks.
- Don't open duplicate issues: check the [data set pages](datasets/) and open issues first.

This is an archival and verification effort, not a rumor hub.
