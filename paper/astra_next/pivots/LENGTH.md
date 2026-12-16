# Which inputs can a shortcut use?

This sensitivity analysis was added on 15 December 2026 UTC after inspecting the two frozen designs, before either parameter study collected responses. We retained both designs. The limits below apply to hypothetical readers given specific information. They give no evidence that a model followed any particular rule.

## Reading across the menu

Start with the [eight visible fields](README.md). Take the two lines starting with “Mode ” that describe the contracts. Count their UTF-8 bytes together, excluding newlines. This number takes a different value for each of the ten projects. It stays the same through swaps and reorderings. The combined width and the eight fields form a key. Code, the argument and result, labels of correct answers, execution histories and row indices are unavailable.

Apply the public rule except at a half prior. In that case, find a question in the same menu with the same width, installed letter and letter used to state the prior. Require a prior of .20 or .80, unit costs, D, k = 1 and h = 4. Return the letter with lower prior probability there. If several questions fit they must all suggest the same letter.

This works on the earlier schedule because the low-prior mode there is the producer. Its probability reaches .50 in the paired arm. With six matches it becomes the better choice. The reader can recover that choice without seeing who ran or the six. On the crossed schedule the half-prior arm contains both possible producers at both match rates. The paired prior supplies a constant letter where four rows need two of each letter.

| Same procedure on both menus, per profile | Earlier | Crossed |
|---|---:|---:|
| Rows | 480 | 960 |
| Distinct keys | 480 | 240 |
| Keys with conflicting targets | 0 | 120 |
| Optimal answers from the batch rule | 480 | 720 |
| Maximum over all fixed tables on the same keys | 480 | 720 |
| Perfect groups of four or sixteen | 120/120 | 0/60 |

The procedure sees the entire question list without answers. Neither local model is given this list. The rule was engineered after studying the schedules. It estimates neither held-out performance nor spontaneous shortcut use. The width of the **first** contract line alone identifies each earlier project too. We use the sum so that reversing the two contract lines cannot change the key.

## Reading two factors with additional length information

Give a reader the cube identity and any common information, including the target function and the mapping from each factor to its text. Supply a length statistic for free on each question, then permit up to two adaptive factor reads. For every value of the statistic in a cube, fit a decision tree to those rows. At depth zero take the majority. At positive depth minimize total mistakes over the possible splits and stopping. This gives an exact per-cube ceiling because every conditional policy is available. It is an upper bound for a reader lacking this calibration.

| Per profile on the crossed design | No free size | User bytes | User tokens | Both |
|---|---:|---:|---:|---:|
| Cubes with constant cue | 120 | 24 | 72 | 24 |
| Correct at zero reads | 720 | 720 | 720 | 720 |
| Correct at one read | 720 | 720 | 720 | 720 |
| Correct at two reads | 720 | 912 | 816 | 912 |
| Perfect cubes at two reads | 0 | 96 | 48 | 96 |

The two tokenizers agree on which changes are informative. The values of their counts need not agree. Bytes distinguish the two producers for every project except U03 and U06. Tokens distinguish them for U02, U08, U09 and U10. With the cue for free, simply read history and parameter in those cases. Elsewhere answer C. U03 and U06 supply 24 cubes or 192 assignments per profile with constant byte and token counts. We show that subset and the six-project token-matched subset separately on complete data. These comparisons confound length with the identities of the projects.

Length is a function of what is displayed. Reading the length as a proxy for the producer is already information about the output. The original two-factor comparison denies this extra information. The ordinary interface places no such restriction on the respondent.

## Rebuilding the counts

The [count vectors](lengths.json) hold one integer per public user message in frozen order. Their checksum is pinned in [the analyzer](length.py). They exclude the chat template, role tokens, model state and output. From byte-verified local layers we read the [GGUF metadata](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md), split ASCII text according to the [DBRX](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp#L299-L304) and [Qwen2](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-vocab.cpp#L381-L389) conventions and merge byte symbols by rank within each piece. Use these definitions as reproducible size statistics. They do not require a claim about a server's exact internal implementation.

~~~sh
python3 -B -S -m paper.astra_next.pivots.menu
python3 -B -S -m paper.astra_next.pivots.length
python3 -B -S -m unittest paper.astra_next.pivots.test_length
~~~

To regenerate the vectors in memory and compare to the saved bytes, append --blobs and the directory of already licensed GGUF blobs to the length command. File names are sha256- followed by the full digest in FILES. No model weights are shipped. Standard replay uses the saved integer vectors. The [aggregate results](length_effect.json) include the best fixed pair when omitting each factor.

After both crossed collections seal, use pivots.length --sealed and pivots.paired after replaying the two primary scorers. Use --write on first generation. We also condition on the service's reported input token count as an extreme sensitivity check. That post-call quantity may reflect template or cache behavior. A reader that knows it in advance can exploit variation unconnected with the assigned factors. Its fitted accuracy gives no estimate of what information was available before responding.
