# If the mix of owners changes

A descriptive supplement to the [project mix analysis](README.md), developed during the Python pilot before inspecting responses or scores. Primary comparison unchanged. This diagnostic fixes every measured grade and varies how many times each entire owner group appears. It does not assign a sampling distribution to real repositories or to model calls.

## Exact enumeration

Start with all nine owners. Click and Jinja have the same owner, Pallets. For each of ten projects compute one pair of Raw minus Masked changes in percentage points for guarded Edit, preservation first and repair second. Each coordinate is an integer. The Raw denominator per endpoint is 100 units of a tenth and the Masked denominator is 20. All four contexts remain together. Repeat for the second model on exactly the same owner draws.

Take nine uniform draws with replacement from these nine owners. A draw of Pallets always contributes both projects. We examine two summaries.

* **Project.** Pool all project occurrences in the draw and give each occurrence equal weight. A draw with h copies of Pallets has 9+h occurrences. At the original one-of-each composition this equals the primary comparison. The expected value of the ratio under resampling can differ from the original value.
* **Owner.** First average a selected owner's projects, then average the nine owner selections. At the original composition this equals the equal-owner alternative.

There are 387,420,489 ordered draws. Sum over 24,310 multiplicity vectors. A vector of counts c contributes 9! divided by the product of the factorials of its counts. Use the same vector for both responses, the two views and both start classes. The [calculator](resampling.py) works with integer counts and rational changes throughout. A [second implementation](../mix_check/README.md) starts at the independent assignment ledger and uses a separate calculation.

## Reading a result

The two marginal ranges give the smallest values whose cumulative mass reaches 2.5% and 97.5%. They may have different coverage when considered together. For a joint description, take the larger absolute deviation of preservation or repair from the original pair in each draw. The smallest radius covering at least 95% of these deviations defines a square around the original point. Include boundary ties. The exact fraction inside and the count meeting both practical targets (P ≥ 5 and R > −5) accompany the radius.

The percentages describe the stated empirical resampling distribution only. In particular, none provides a confidence bound for performance on an unseen population of projects, a noninferiority test, a p-value or an estimate of run-to-run variation. All nine owners came from a purposive sample, and one owner supplies both a release task and an option task. Resampling does not introduce new types of task.

## Commands

Use Python 3.11 or newer from the repository root. The first command runs on artificial data. The second requires the complete, scored transfer study. Add `--write` once to create the summary if reproducing from earlier stages.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.sensitivity.test_resampling
python3 -B -S -m paper.astra_next.sensitivity.resampling --sealed
~~~
