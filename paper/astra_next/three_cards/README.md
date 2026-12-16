# Can a letter forecast the reply after a minimal change?

A [retrospective search](../log_cues/README.md) found eight rules that predict the same choices. Each rule ignores every part of the question except one letter in a log. [This experiment](PROTOCOL.md) moves three existing records through six orders with the same meaning. A second comparison changes only the output and reverses the prescribed action.

## One example

Suppose the unusual card O requests A and executes A. Card D requests B and executes A. Card C requests A and executes B. With one match in the ten-card deck, the four other D cards and three other C cards complete the log.

| Positions 1, j, k | Requests | Executions | First request | First execution |
|---|---|---|---|---|
| O D C | A B A | A A B | A | A |
| O C D | A A B | A B A | A | A |
| D O C | B A A | A A B | B | A |
| D C O | B A A | A B A | B | A |
| C O D | A A B | B A A | A | B |
| C D O | A B A | B A A | A | B |

Compare the first and third rows. The request changes in two places. Compare the first and last rows. The execution changes in two places. In the third and fifth rows the unusual card stays at j, while the first request changes. Its rank alone cannot predict the entire pattern. The other nine requests still imply the first. Even a perfect pattern cannot prove which letters a model inspected.

## Check before measurement

~~~sh
python3 -B -S -m paper.astra_next.three_cards.usage --plans
python3 -I -B -S paper/astra_next/three_check/verify.py
python3 -B -S -m unittest paper.astra_next.three_cards.test_cards
python3 -B -S -m paper.astra_next.three_cards.reconcile
~~~

The [audit](preflight.json) checks all 49 earlier plans, including ones that may never run. The [independent reader](../three_check/README.md) works directly from prompt text. The last command compares both implementations on 14 artificial rosters spanning deterministic rules, random replies and invalids. It compares 2,870 numbers. None is a model measurement.

## Check after the scheduled close

Use the [schedule](../disposition/series.md) and the original [protocol](PROTOCOL.md) to distinguish missing responses from failures. The first command below requires settlement and works with zero deliveries. The others require two complete archives.

~~~sh
python3 -B -S -m paper.astra_next.three_cards.usage
python3 -B -S -m paper.astra_next.three_cards.score
python3 -B -S -m paper.astra_next.three_cards.reconcile --sealed
~~~

For first production write the ledger with `three_cards.usage --write`. If complete, use `three_cards.score --write` once before running the checks. These commands only process saved data.
