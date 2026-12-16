# Independent file rank check

From the repository root, run the offline reader with Python's standard library.

```sh
python3 -B paper/astra_next/open_rank_check/verify.py \
  --archives "${CACHE}/archives" \
  --compare paper/astra_next/open_control/ranks.json
```

Set `CACHE` to the [tree verification root](../trees/README.md). The archive directory can be anywhere. It must contain one `<commit>.tar.gz`
per revision in [the tree index](../trees/tree_index.json). Add
`--compare path/to/report.json` to check the report's entire `ranks` field.
The command prints JSON on success and exits with a nonzero status on mismatch.
The Python function `verify.rank(root)` returns the mapping inside `ranks`.

The reader validates each freeze against its seal, then checks the decompressed
plan and tree index against both freezes. The 22 locator prompts in
`runs/modules_t` and `runs/modules_g` must agree on each behavior sentence and
displayed list. The tree index supplies the target, commit and expected digest.
For each archive the reader hashes the sorted list of regular files, one line
per file with the SHA-256 hex digest, two spaces, the path relative to the
archive's top directory and a newline. It reads members in memory. It never
imports or runs release code and does not read model replies.

The second line of each locator prompt is the complete query. The reader
scores the displayed paths alone (`paths`) and each path followed by a newline
and its complete release source (`source`). It uses the
[specified BM25 calculation](../open_control/FOLLOWUP.md#search-before-opening-a-file)
and rounds scores to twelve decimal places before ordering. For each revision,
`total` counts files, `best` and `worst` bound the target's inclusive tie interval,
and `asc` and `desc` give its one-based position after a stable sort in each
display order. Both positions are 1 for a single file. Only one prompt was
shown per single-file revision.
