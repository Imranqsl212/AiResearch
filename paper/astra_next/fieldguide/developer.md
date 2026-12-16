# Should the sorter keep both eights?

Your sorter keeps repeated values. A log shows only one copy of 8. Is the missing copy a defect, or did the customer ask for a unique index?

| Input | Installed sorter | Logged output |
| --- | --- | --- |
| [8, −2, 8] | [−2, 8, 8] | [−2, 8] |

## Who chose the program that ran?

A client can specify the expected output. Here the runner only reports what it executed. Find out how it picked the program before treating that output as a test.

Each of ten cards tells the runner to follow the request (a match) or run the other program. The log covers all ten. Today it draws one uniformly. If both requests are equally likely and the installed code gives no clue, six matches mean a 60% chance the client wants the index.

## Which action has the lowest expected cost?

Keep the sorter, switch to the index, or ask. A wrong result costs 100 points. Pay the fee whenever you ask. The client replies correctly before the deadline in 80% of cases. On timeout, keep the sorter. A failed edit breaks both behaviors.

| Matches | Edit works | Fee | Keep | Switch | Ask | Best action |
| --- | --- | --- | --- | --- | --- | --- |
| 4/10 | 100% | 45 | 40 | 60 | 53 | KEEP |
| 6/10 | 100% | 45 | 60 | 40 | 57 | SWITCH |
| 6/10 | 100% | 5 | 60 | 40 | 17 | ASK |
| 6/10 | 50% | 45 | 60 | 70 | 81 | KEEP |

In the third row, pay 5 to ask. A timeout costs another 100 only when the client needs the index. The expected cost is 5 + 0.20 × 0.60 × 100 = 17. In the final row a switch succeeds only half the time, so keeping the sorter is safer.

## What to check before merging

Ask what should happen on [8, 8]. Pass the answer to the editor and turn it into a test. Check the delivered file. Count repairs and damage to working code separately.

In a ten-project Python pilot, simulated clients requested a change in 40 cases per model. Qwen3 selected the requested mode in 22 cases and Granite in 9. Asked to replace the function, neither delivered a single repair. The sorter costs above are illustrative.

Try [the demo](../demo/index.html) to vary the costs. See [Table 6 in the paper](../output/pdf/blind.pdf) for the Python pilot.
