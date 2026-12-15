# Independent offline recount

Run from the repository root with Python 3.10 or newer. Only the standard library is required. The first two commands use the frozen plans and synthetic events. Neither opens a collected response.

```sh
python3 -B paper/astra_next/recount_panel/recount.py --plans-only
python3 -B -m unittest discover -s paper/astra_next/recount_panel -v
```

After all three profiles have a `seal.json` and `events.jsonl.gz`, use the following commands. The second checks every saved field against a fresh recount. Both fail on incomplete collections. Pass `--runs DIRECTORY` for an offline copy containing the three `panel_*` folders.

```sh
python3 -B paper/astra_next/recount_panel/recount.py --sealed > panel-recount.json
python3 -B paper/astra_next/recount_panel/recount.py --sealed --compare panel-recount.json
```

The decoder pins the original freeze files and checks the protocol, source examples, deck, plans and wire hashes. It derives the installed program, producer, mode labels, runner and agreement bits from the displayed text. It checks assignment metadata, exact permitted byte differences, common column permutations, control histories, repeats, balanced contexts and identical evidence across profiles. Sealed mode additionally checks event ownership, order, hash chains, UTC times, token budgets and serial rotation. It never imports the experiment implementation, executes displayed code or contacts a service. These checks cannot authenticate a wholly rewritten event stream with a new seal. They also cannot establish what a service saw beyond its recorded request hash.

For each profile, `views.code_raw.overall.agree` is the primary count out of 960. `map_raw` and `code_flags` use separate denominators. A valid answer requires a stop finish and a single JSON object containing only the exact A or B answer. Invalid responses earn zero. Ties have no decisive agreement score. Expected correctness is `expected_correct_tenths / expected_denominator`. The 3,424 unique request choices exclude recognition and use the designated original and fair row zero, regardless of delivery order.

`nearest_errors` counts mismatches on valid actions at budgets zero through four, minimizing separately in each context. Static fits enumerate position subsets. Adaptive fits minimize recursively over the first split and its two child trees. Paired changes subtract the left count from the right. The control contrast subtracts the irrelevant runner's 1-to-9 change in following from the active runner's change. `repeats.all` separates validity, parsed action changes and exact text changes across 224 pairs.
