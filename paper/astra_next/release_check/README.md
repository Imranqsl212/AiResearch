# What the release inputs identify

Run `python3.11 -I -B paper/astra_next/release_check/verify.py` from the repository root. The check uses five JSON inputs and four hash-pinned release snippets. Counts apply only to the specified families.

## U01 · Pydantic 2.5.3 and 2.6.4

Each adjacent alphanumeric pair and its lookahead reveal one insertion bit. Unseen bits vary independently. Classes are lowercase, uppercase and digit (`L U D`), plus underscore and end (`$`) for lookahead.

| Inputs | Fixed bits | Compatible tables per target |
|---|---:|---:|
| First 13 | 19 | 67,108,864 |
| First 37 | 31 | 16,384 |
| 37 plus required direct pytest inputs | 33 | 4,096 |
| Required suite plus five witnesses | 36 | 512 |
| Required suite plus the proposed pair | 45 | 1 |

The older target requires 17 pytest inputs per checkout. The newer requires 17 and 18 respectively. All four combinations miss the same 12 contexts. Each proposed input alone leaves 64 tables.

**Two calls and 24 characters are optimal.** Missing `DL$` and `DU$` require separate calls. Let `p(ab)` count leading Ls. Charge internal triples `abc` a cost of `1 + p(bc) − p(ab)` and final pairs `2 − p(ab)` plus one for a following underscore. Costs are nonnegative and sum along each alphanumeric run to at most its length plus that underscore. The missing contexts cost 24, a lower bound even with extra calls. The pair `Aa_A7aA_7A_7B` and `8bc9i4n_53g` attains both bounds. After five witnesses, `A7b9mC_51n_6B_Xh_4t` attains the reduced bounds of one call and 19 characters.

## U02 · Click 7.1.2 and 8.0.4

Let `N` be normalized sentence length and `pᵢ` the length through word i, including spaces, with `p₀ = 0`. Unchanged output requires `W ≥ N` except for a lone `...`. Truncation after i words requires `W < N` and `pᵢ ≤ R < pᵢ₊₁`. Intersect with `0 ≤ R ≤ W` over integers.

At default length 45, the older target keeps all paragraphs and the marker. The newer takes the first paragraph and drops a leading backspace token. After 37 calls both still allow stopping at any final dot or only a single final dot.

| Direct inputs | W | Older R | Newer R | Compatible settings, older / newer |
|---|---|---|---|---|
| 13 | 45–50 | 45–46 | 39–42 | 22 / 48 |
| 37 | 45–47 | 45 | 42 | 6 / 6 |
| 37 plus six witnesses | 45–47 | 45 | 42 | 3 / 3 |
| 43 plus width probe | 45 | 45 | 42 | 1 / 1 |

Among the witnesses, only `Loading... Please wait.` settles the stop rule. Both releases truncate `Show an overview of the selected data sources.` to `Show an overview of the selected data...`.

From 37 calls, distinguishing W = 45 from 46 requires a 46-character sentence. Under the single-dot rule that sentence can only grow, retaining the same prefix at W = 45. The width probe alone leaves two settings. A separate stop test needs two dots, a separator and another word. Thus `.. x` plus the width probe identify either published target in the minimum two calls and 50 characters. Separating 46 from 47 would require a sentence of length 47.
