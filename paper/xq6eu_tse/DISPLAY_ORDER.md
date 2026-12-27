# What if a tool sorts the same two probabilities?

**Exploratory, using archived responses.** [Plan](OBSERVER_PLAN.md), [primary reconstruction](display_order.py), [independent enumeration](check_display.py). No change to H1 or to the equal-order posterior arm. The analysis indexes existing replies, including their original places in the run. It cannot predict the effects of rerunning a newly ordered schedule.

## A practically relevant choice of direction

A caller can print the numerically larger posterior first without knowing the actual request, outputs on later inputs or which choice the model will make. Moving a particular file from the first to the second row answers a different question. That file can be more likely on one item and less likely on the next. Sorting by probability orients every comparison by the same publicly visible feature.

Within each project, profile, menu, label assignment, observation and rate, recover the two posterior prompts. Require the same two lines in reverse order and exactly the stated message after removing the posterior block. The rows name physical settings. A-first means printing the setting assigned to A first. It does not add letters to the probability rows. Choosing a row order **selects a recorded model response**, which can choose either file. The separate mode rule picks a file directly. Both sorts average the two responses on a tie. The rule resolves ties with file zero. Any deterministic choice costs the same there under symmetric typed loss.

Let m be the more likely request. When the two probabilities differ, they are 0.9 and 0.1. For project j with d_j distinguishing calls out of eight, a switch from the less likely file to m reduces expected mismatch by 0.8 d_j / 8. Stable choices and probability ties contribute zero. All weights on requests, layouts, projects and profiles are those of the original balanced comparison. Pooling pairs directly would give less weight to projects with indistinguishable calibration outputs.

## Main schedule

Percentages are risks. The spread is smaller-first risk minus larger-first risk in percentage points. The three implemented profiles have weight one third each, including the loader-adjusted Rnj that failed one copying control.

| Profile | Stated only | Both orders equally | Larger first | Smaller first | Spread |
|---|---:|---:|---:|---:|---:|
| OLMo | 36.7292 | 27.1771 | 21.0417 | 33.3125 | 12.2708 |
| Rnj | 34.6042 | 34.0000 | 33.2708 | 34.7292 | 1.4583 |
| Gemma | 33.4167 | 31.5000 | 30.5833 | 32.4167 | 1.8333 |
| Equal profiles | 34.9167 | 30.8924 | 28.2986 | 33.4861 | 5.1875 |

* The spread is positive in 24 projects, negative in three and zero in three. The descriptive paired 95% project bootstrap spans 3.6806 to 6.7083 pp. Grouping linked projects gives 3.6458 to 6.5954 pp. Each resample preserves all paired decisions and the original weights inside each project. These intervals summarize dispersion on a purposive panel. They have no assigned confirmatory error rate.
* Against stated reliability alone, larger first gains 6.6181 pp (27 projects better, zero worse, three tied) and smaller first gains 1.4306 pp (19 better, six worse, five tied). The six reversals are P09, P15, P16, P20, P26 and P27. A shared ordering mixture with larger-first probability p therefore has a positive average advantage over the full unit interval. A project-specific mixture need not have the same endpoints. Do not apply the registered H1 threshold to these post hoc contrasts.
* Rnj alone loses 0.1250 pp against stated when the smaller probability is first and gains 1.3333 pp in the opposite order. It breaks even at p = 3/35. One run configuration cannot identify why that happens. The rule choosing the more probable setting directly achieves 9.3333% risk on this panel. A better sort does not close that gap.
* Even without sorting, changing the anchor matters. File zero first versus file one first gives 30.7361% versus 31.0486%. The setting assigned to A first versus B first gives 28.7014% versus 33.0833%. Printing in menu order versus its reverse gives 30.0486% versus 31.7361%. Each complementary pair has the same balanced midpoint. These are overlapping summaries of the same responses.

## Which changes reach the program?

Of 1,296 matched pairs with a unique mode, 614 selected the more likely setting twice and 435 selected the less likely one twice. Another 187 selected whichever setting was listed first in the probability block and 60 selected whichever was listed second. Their selected files differed on 1,047 and 300 withheld call comparisons respectively. Thus the spread is exactly

    0.8 × (1047 − 300) / (30 × 3 × 16 × 8) = 83/1600.

The denominator here uses 16 layouts per informative project-profile, with zero contributions from the three shared projects. There are only eight matched pairs per profile on each shared project. Of the 72 tied pairs, 48 selected the same setting twice, 23 selected the first row and one selected the second. Those 24 switches changed 120 call results despite zero change in symmetric expected loss. Across all 1,368 pairs there were 271 file switches and 1,467 changed results out of 10,944 paired calls. In 191 switches the original check accepted either file, masking 977 changed calls. These are raw counts on the recorded layouts. Neither the pairs nor the calls are independent projects or verified defects.

## Scope and falsification

The code-omitted condition has a 4.8750 pp spread. Rnj's contribution there reverses sign (−1.0625 pp). Just 98 of 187 informative first-row patterns remain first-row patterns when code is omitted. On the same six projects in the main and repeat schedules the spreads are 3.2292 and 3.5069 pp. Of 264 main pairs in this subset, 261 retain their coarse response class in the repeat. This classification does not distinguish which tied setting was selected twice. The repeat is a limited stability check. Neither comparison adds independent projects.

Changing line order also changes token order and run position. A position preference, label association, local matching, prior exposure or response drift could generate the same choices. No latent reasoning process is identified. The posterior supplies a deterministic calculation from the stated facts, so the contrast cannot isolate a gain in information. See the [chronological sensitivity](SEQUENCE.md) and [original direction](PRESENTATION.md). The important intervention for a tool designer is how it presents quantities already available to the caller.

## Data and verification

* [Links](results/sort_links.csv) indexes H, S and each P response by one-based lane position. Read each position with its mode and profile. Each H reply appears twice, once per rate. A pair compares two distinct P positions. The companion [switch counts](results/sort_switches.csv) and [class transitions](results/sort_persistence.csv) report raw denominators.
* [Cells](results/sort_cells.csv) and [summaries](results/sort_risks.csv) preserve exact rational risks. Wrong0 and wrong1 are joint masses of a particular true request and the opposite choice. Pass and false are unconditional probabilities for the existing check. File and call changes are relative to stated. The [mixtures](results/sort_mixtures.csv) and [intervals](results/sort_intervals.csv) use exact endpoints. The latter follow the original 10,000 CPython 3.11 draws with seed 20261222 and one-based ranks 250 and 9,750, repeated separately for 25 linked components.
* The first script rebuilds message and journal identities and reconciles registered margins. The second reads the pinned S8 archive without importing the first scorer. It checks both execution passes and receipt chains, reconstructs the task grid, and enumerates 320 equally likely combinations per project and profile from the two true requests, two rates, ten noise tickets, four layouts and two row-order draws. The scripts share the archived evidence. Agreement is a computational check, not an independent study.
* All included positions are valid. An absent, inconsistent or invalid record stops the retrospective calculation. The original invalid and missing rules remain in force for the registered analysis.

Run from the repository root with no network or model.

~~~sh
python3.11 -ISB paper/xq6eu_tse/test_display_order.py
python3.11 -ISB paper/xq6eu_tse/display_order.py
python3.11 -ISB paper/xq6eu_tse/check_display.py
~~~
