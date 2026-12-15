# Independent replay of dual tallies

Run these commands from the repository root with Python 3.10 or newer. The
verifier uses the standard library, reads local files and prints JSON. It
imports no study code, sends no requests and writes no results.

## Before collection

    python3 -I -B -S paper/astra_next/dual_audit/test_verify.py
    python3 -I -B -S paper/astra_next/dual_audit/verify.py --plans

The tests construct cases, plans, seals, receipts and claimed scores in memory.
The plan check opens only the registrations, plans, cases and bound sources.
It pins the two original forecast headers and the dual roster checksum list
by SHA-256. Profile t is Qwen3 and profile g is Granite.

For each of the 400 original questions per profile the verifier matches the
contracts, installed code and observed output to the public Python case. It
counts agreements in today's runner history and checks that the original Raw
and Count questions differ only in the tally. It then reconstructs each new
prompt byte for byte, including the executed mode, definitions, statistic,
displayed digit and final target letter. Trial IDs, positions, model manifests,
generation settings, answer schemas and request digests must agree.

Each of ten matched project blocks must contain all 64 combinations of two
installations, two producers, four agreement counts (1, 4, 6, 9), two targets
and two statistics. The frozen hashes bind the order inside each block. The
audit checks block membership independently of the primary shuffle algorithm.

## After both dual archives have been sealed

    python3 -I -B -S paper/astra_next/dual_audit/verify.py --sealed

Both seal headers and counts must pass before either archive is read. The
audit checks canonical records, archive hashes, linked starts and receipts,
model identity, token counts, response hashes, UTC order and dispatch
deadlines. The observed block sequence must match the registered schedule,
with each profile first in five projects. Only then does the verifier compare
its recount with `dual_tally/results.json`.

Only a completed response with exactly one JSON field named `answer` and a
string from `"0"` through `"10"` is valid. An invalid report earns no match.
The other valid reports in that quartet still contribute to individual totals
and to loss. Every quartet stays in the denominator.

The verifier reads the target and displayed count from the prompt. To obtain
the probability in tenths, it counts how many of the ten cards would produce
the observed mode from the requested target. For an answer f and that count p,
the expected binary Brier loss in hundredths is

    (p * (10 - f)^2 + (10 - p) * f^2) / 10

`Brier100` sums this integer over valid reports. Divide by 100 times the
valid count for mean loss. The audit checks the following totals overall,
by project and by agreement count. It also compares producer totals and the
majority criterion when supplied.

| Fields | Meaning |
|---|---|
| quartets | Assigned groups of four reports |
| printed, correct, constant | All four follow their displayed digit, give the right probability, or give the same answer, respectively |
| both_sums | The A and B reports sum to ten under each statistic |
| both_stable | Each target gets the same report under both statistics |
| valid, exact, copied | Individual reports that parse, equal the probability, or equal the displayed digit |
| aligned_exact, opposed_exact | Exact reports where the displayed digit agrees or disagrees with the right probability |
| Brier100 | Sum of expected losses in hundredths |

The quartet pattern counts require all four reports to be valid. Other
primary analyses, including pooling, owner sensitivity and interruption
bounds, fall outside this recount.

## Original forecast replay

    python3 -I -B -S paper/astra_next/dual_audit/verify.py --retrospective

This mode reads the two original forecast registrations and sealed archives
along with their public cases. It works independently of dual collection.
Each profile has Raw and Count summaries for all 200 reports, the 160
non-midpoint reports under `eligible`, each visible producer, each agreement
count and each producer by count. The rate keys refer to agreements,
including 5.

Each summary gives `n`, `valid`, `exact`, `copied` and `Brier100` for the
original question about mode A. For Raw, `copied` is null because no tally
was shown. Two further diagnostics reinterpret the same reports as forecasts
that the client requested the observed producer. `rate_hits` counts reports
matching the number of agreements, even when the number was hidden.
`reinterpreted100` sums expected losses in hundredths for this interpretation.
Both diagnostics use valid reports only.

Callers that already validated the original waves may supply both
`record.finished` return values directly.

    from paper.astra_next.dual_audit.verify import retrospective
    result = retrospective({"forecast_t": finished_t, "forecast_g": finished_g})
    cell = result["g"]["count"]["by_producer_rate"]["B"]["4"]

The callable checks the supplied rows against the frozen assignments and
reconstructs the canonical stream to check its sealed digest.
