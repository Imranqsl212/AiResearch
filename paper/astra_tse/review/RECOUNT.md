# Independent reconstruction of the archived responses

An internal AI statistician started with a fresh conversation on 16 December 2026.
Its instructions named the release records, the two protocols, the recovery rule
and the case file. The request gave no expected counts or earlier verdicts.
The statistician could read the same workspace. The separation was by instruction,
without an access barrier. The plans contain design metadata and the transcripts
contain the model replies. This check supplies neither an outside replication nor
a human judgment of what a particular user meant.

The first reader uses the experiment's parser. The second reader in
[recount.py](../checks/recount.py) imports only the Python standard library.
It reconstructs the selected site from the rendered signature, the two choices
from the menu sentence, and the installed and displayed values separately.
It uses the ticket or counts the cards to score the choice. No parser executes
the proposed code. The script checks plan hashes, receipt order and the four
complete release seals. The main analysis also checks the separate closure
record for the incomplete wave. The short [letter reader](../checks/headline.py)
enumerates the possible requests and card positions for each observed binding.

## What the comparison tests

The independently written reader accepts typed scalar constants and signed
numbers. It allows up to 4,096 characters when parsing an expression. The original
reader limits scalar input to 250 characters, and the secondary extraction limits
the reply to 1,024. The implementations also differ in the handling of fenced
text and some syntactic forms. Agreement here applies to the observed strings.
Use the original reader to grade a future model under this protocol.

For every received trial the reconciliation checks the identifier, site, base,
assignment of A, displayed value, arm, target, primary selection and, where
applicable, the secondary selection. It checks missing records by roster before
comparing aggregate results. Each masked trial has one identifier even though
the score uses it under two regimes. The short reader also checks every
letter-interface installation, including the optimistic bounds on reinterpretation.

| Roster | Planned | Received | Started without a reply | Unstarted | Disagreements on received trials |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 literal | 600 | 600 | 0 | 0 | 0 |
| Qwen3 letter | 600 | 600 | 0 | 0 | 0 |
| Ministral literal | 600 | 600 | 0 | 0 | 0 |
| Ministral letter | 600 | 600 | 0 | 0 | 0 |
| Qwen2.5-Coder literal | 600 | 270 | 1 | 329 | 0 |
| Granite literal | 600 | 0 | 0 | 600 | — |
| Total | 3,600 | 2,670 | 1 | 929 | 0 |

All 1,470 observed literal responses also agreed under secondary extraction.
The incomplete Coder roster permits 3 to 36 strict successes in the four-order
control and 0 to 33 in the evidence task on the planned 60 installations.
No result can be estimated for Granite. A missing response contributes no
observed success or failure.

## Further checks in this edition

The [matched comparison](../checks/crosstab.py) joins the two tasks on the
installed and displayed values, option assignment and best physical target.
It verifies all 1,068 match rows and both complete secondary summaries.
The resampling audit uses these prompt readers and separately counts raw
answer equivalence. It checks all 1,800 numbers for 360 estimates against
the stored intervals and deletion ranges. A second check of [the exact
distributions](../results/finite.json) conditions on the three repeated
namespaces and verifies every endpoint and threshold mass. These checks
were written with access to the results. See the [procedure](../analysis/paired.md).

## Rechecking the display groups and the masked comparisons

[One analysis](../analysis/display.py) reads the installation and pair tables.
[A second calculation](../checks/display.py) shares a parser with the joint
reply audit. It reconstructs each five-prompt menu from prompt text and saved
events, enumerates the ten equally likely cases for each visible deck and
verifies every row of the [menu table](../results/display.csv). It checks the
changes against the masked decisions and all 30 package contrasts per condition.
This additional calculation was written with knowledge of the results. It reuses
the prompts and responses. A comparison between packages cannot establish how
one package would fare with the other display.

## What an individual correction can change

The [first calculation](../analysis/replacements.py) sorts the number of
wrong replies per unit and adds the cheapest corrections. The [second
calculation](../checks/replacements.py) reconstructs the original targets
from prompt text. It considers leaving or correcting each unit and retains
the minimum cost at every target. This checks the entire curve and the
two direct margins under each interface. Neither calculation estimates
the probability of different outputs on a second run.

## How to check

Run these commands from the root of the reproduction directory with Python 3.11.

```sh
python3.11 -B -S -m paper.astra_tse.checks.recount
python3.11 -B -S -m paper.astra_tse.checks.reconcile
python3.11 -B -S -m paper.astra_tse.checks.bootstrap
python3.11 -B -S -m paper.astra_tse.checks.finite
python3.11 -B -S -m paper.astra_tse.checks.display
python3.11 -B -S -m paper.astra_tse.checks.replacements
```

[recount.json](recount.json) holds the comparison, including the full paired
transition counts. Run the first command with `--json` to emit the per-trial
grades. Each row begins with the fields in its grade column list. The last
field is present only for literal trials. X denotes an unusable reply. A null
choice denotes a missing reply. The masked target is also null.

After the independent run the coordinator adapted the reader's paths and command
line for distribution and added a guard against disabling validation assertions.
The sorted, compact JSON of the full independent result retained the same SHA-256,
`cb6cb8eb2aee14269aeb6301e075b725f5c7406d434c06129f2b30548ed894ab`.
The comparison script and the short reader were written with knowledge of the study
results. Neither serves as an additional blinded evaluator.
