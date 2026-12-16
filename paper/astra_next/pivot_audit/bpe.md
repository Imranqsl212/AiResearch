# Independent reconstruction of the pivot length vectors

Run with Python 3.11 or newer from the repository root.

```sh
python3 -I -B -S paper/astra_next/pivot_audit/bpe.py --self-test
python3 -I -B -S paper/astra_next/pivot_audit/bpe.py
```

The first command checks lexical boundaries, overlaps and competing ranks
without files. The second requires both local GGUF layers. Use
`--blobs DIR` to supply a directory containing the pinned `sha256-…` files.
The script hashes each entire layer, then reads only its first 6 MiB for
tokenizer metadata. It also pins both uncompressed assignment rosters
and the archived length file. It opens the latter only after reconstructing
both vectors. No inference or response data enter the check.

## Agreement in frozen order

Each cell below counts only the user string. The two profiles have different
tokenizers and roster orders. There were zero differences at all 1,920
positions against [the archived vectors](../pivots/lengths.json).

| Profile | Rows | Minimum | Maximum | Total | Distinct lexical pieces |
| --- | ---: | ---: | ---: | ---: | ---: |
| g, dbrx | 960 | 416 | 862 | 548,736 | 867 |
| t, qwen2 | 960 | 424 | 870 | 559,248 | 841 |

The SHA-256 digests below use the compact JSON integer array without
spaces or terminal newline.

- g `a471c311678a7a6196897f59a919f396240f38f1d5f0ccc9898dff2fb6706c51`
- t `955033ebc3b842ad8b9889d9cd146f130955888247b7f88aceeba859ac8f99c1`

## Construction and limits

The reader locates unique length-prefixed keys directly in each pinned
prefix and checks types and counts. It retains vocabulary entries and
merges only for substrings of observed pieces. A character scanner handles
the observed alphabet of printable ASCII and line feeds, with contractions,
letter runs, digit runs of at most three for g or one for t, punctuation
and whitespace. Space and line feed map to U+0120 and U+010A. The base
vocabulary slots and ordinary token types are checked against the data.

For each lexical piece, consider every substring that can be built by a
merge. In these data each resulting string has one split, and each operand
is either an initial symbol or the result of an earlier rank. Both conditions
are checked. Sort the possible events by rank then starting offset. Track
the set of surviving boundaries, initially all offsets. Delete a split
exactly when its two endpoints and its split are the only surviving
boundaries on that closed interval. This means the operands are adjacent
tokens. A skipped event cannot become newly available at a later rank,
because its operands could only have formed earlier. Equal-rank overlaps
resolve leftmost first. Thus this one pass implements greedy ranked merges.
The checker also verifies terminal vocabulary membership and absence of
any remaining eligible pair.

This is a finite check under explicit lexical conventions. GGUF names alone
do not specify the scanner. Agreement of lengths does not establish token
ID equality or the served context length. Chat framing, special tokens,
non-ASCII strings and runtime behavior are outside its scope.

## Giving exact length to a two-read rule

In each of 120 cubes per profile, fix project, family and mode labels.
For the three binary factors of arm, producer and history, enumerate the
62 distinct Boolean functions available from two adaptive queries. Allow
a different function in each exact length class within each cube. The
test uses the design truth table checked separately by [design.py](design.py).

| Extra information | Cubes revealing producer | Maximum correct out of 960 |
| --- | ---: | ---: |
| None | 0 | 720 |
| Token count | 48 | 816 |
| Byte count | 96 | 912 |
| Both counts | 96 | 912 |

In both profiles each partition is constant or exactly the producer split.
The best two-read score is six or eight respectively. Token count separates
the producer on U02, U08, U09 and U10. Byte count also works on U01, U04,
U05 and U07. These are fitted capacities with the cube and exact length
available for free. They cannot establish what information any model used.
