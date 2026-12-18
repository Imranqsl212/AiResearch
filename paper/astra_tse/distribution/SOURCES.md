# Optional source verification

The study uses two historical source distributions for each of 60 packages. The [catalogue](archives.csv) has a row for each of these 120 files. It includes the release, exact source URL, compressed size in bytes, archive SHA-256, module path inside the archive and SHA-256 of its bytes. No package source archive is redistributed in the companion.

From the extracted root, check the catalogue against the saved selection data. The archive URLs and sizes are fixed. This operation reads only the companion.

```sh
python3.11 -B -S -m paper.astra_tse.distribution.sources
```

## Use a local cache

Set `cache` to a directory containing archives named by their SHA-256 digest with suffix `.tar.gz`. Supply additional directories after the first if necessary. Neither command below accesses a network, installs packages, executes their code or invokes a model. The first command checks the compressed bytes. The second locates the original default and independently reconstructs the edited module. With `--search` it also verifies the source locations cited in the release notes audit.

```sh
python3.11 -B -S -m paper.astra_tse.distribution.sources --cache "$cache"
python3.11 -B -S -m paper.astra_tse.checks.source_audit "$cache" --search
```

To check a smaller range, add `--start 9 --stop 9` to **each** command for Click (R009), or use any inclusive range of site numbers between 1 and 60. Site numbers refer to [cases.json](../../astra_next/release_expansion/cases.json). Its first 60 entries are the study frame. The final eligible site is outside it.

## Obtain missing archives from PyPI

Only the next example contacts a public server. The exact compressed sizes sum to 88,081,501 bytes. Use a new directory or an existing archive cache. Every missing archive is fetched serially from its earlier URL. The command verifies size and digest before saving it and leaves existing files in place. If the service no longer offers an archive, retain the missing record. A different distribution or version changes the evidence.

```sh
cache="$(mktemp -d)"
python3.11 -B -S -m paper.astra_tse.distribution.sources --cache "$cache" --download
```

The scope is the 120 files that supplied the selected installations. Checking the earlier discovery screen also requires unselected sources. The full historical checkout retains [that procedure](../../astra_next/release_expansion/README.md). The [optional caller replication](../replay/README.md) is a separate exercise that imports archived Python modules in isolated processes on macOS.
