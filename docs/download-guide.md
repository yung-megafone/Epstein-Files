# Download guide

[← Back to the index](../README.md)

Every [data set page](../datasets/) lists its sources in order of preference. There are three kinds:

| Method | Best for | Caveats |
|---|---|---|
| **Torrent** (recommended) | Large sets, unreliable connections, helping preserve | Needs a BitTorrent client |
| **Internet Archive / HTTP mirror** | Small sets, networks that block BitTorrent | Can be slow; resume support varies |
| **Official DOJ** | Provenance | The original zip links are all deprecated. The DOJ still serves files individually for viewing, but that corpus's completeness is unverified. |

## Using a torrent

1. **Install a client:** [qBittorrent](https://www.qbittorrent.org/) (Windows/Linux/macOS) or [Transmission](https://transmissionbt.com/) (macOS/Linux).
2. **Get the torrent.** Either download the `.torrent` file linked on the data set page, or copy the magnet link: hover the code block and click the copy button.
3. **Add it.**
   - qBittorrent: *File → Add Torrent Link*, paste, *Download*. For a `.torrent` file: *File → Add Torrent File*.
   - Transmission: *Open URL*, paste, confirm.
4. **Check the size** when it finishes. Data sets range from about 50 MB to 180+ GB, and the expected size is on each page.
5. **Keep seeding.** Leave the client running so others can get it too.

## Verify your download

Most sources list a SHA256 hash. Compute yours and compare.

Linux / macOS:

```bash
sha256sum "DataSet 10.zip"      # macOS: shasum -a 256 "DataSet 10.zip"
```

Windows PowerShell:

```powershell
Get-FileHash "DataSet 10.zip" -Algorithm SHA256
```

Case doesn't matter when comparing. If your hash doesn't match any listed for that data set, please [report it](https://github.com/yung-megafone/Epstein-Files/issues/new?template=new-source.yml), even if you're not sure. Mismatches are how problems get found.

> Hashes listed for torrents of extracted folders (e.g. `VOL00001`) refer to how the contributor packaged them, and may not be directly comparable to the DOJ zip hash.
