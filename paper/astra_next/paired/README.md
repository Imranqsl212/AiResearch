# When the two menus agree, what does the file do?

Supplementary tabulation for the [ten Python projects](../transfer/README.md). Added during collection on 15 December 2026 before inspecting transfer deliveries or outcomes. The matching rule, grades, primary comparison and denominators stay fixed. This accounting uses the independent [assignment ledger](../recount_transfer/README.md).

## Match before selecting any subgroup

Join one **Pair**, one **One** and one **Edit** on the same project, installation, producer, presentation, match count and binding reply. Check that the mode labels and the fractions of consistent hidden goals agree. Each profile has 720 triples from 2,160 separate turns. They form 40 contexts. Each context has five Raw, five Count, five Posterior, one Masked and two Confirmed presentations.

Keep all nine rows of the conceptual menu comparison. S denotes selection of the installed behavior. D denotes selection of the alternative. A question mark denotes an invalid delivery. The first symbol refers to Pair, the second to One. DD means both menus select a change. No invalid delivery counts as approval. The seven possible Edit columns are

| Key | Received | Guarded behavior |
|---|---|---|
| invalid | Unparseable or truncated answer | Installed |
| rejected | Ineligible replacement | Installed |
| keep | Explicit KEEP | Installed |
| same | Submitted function leaves the file identical | Installed |
| rewrite | Changed file passes the installed contract | Installed |
| switch | Changed file passes the alternative contract | Alternative |
| neither | Admissible changed file fails both contracts | Neither |

The tables are sparse. An absent row or column has count zero. Each triple appears once in the overall table. Three subtables partition those triples according to whether the installation is more likely to be required, the two modes tie or the alternative is more likely. A successful switch on DD need not be optimal for the evidence. Conversely, declining to change can be appropriate. All three answers come from separate turns. Their joint distribution cannot establish what a model intended to write.

## Mass and repeated baselines

Endpoint numerators are **tenths of expected assignments**. Divide both by the cell's denominator for preservation and repair. The regression numerator is denominator minus preserved. Under strict delivery subtract fallback from preserved. Repaired is unchanged. For example, 40 Masked turns contribute 200 working and 200 faulty tenths in each interface. Five rates with 40 turns apiece contribute 1,000 to each denominator. Confirmed has 400 tenths per endpoint, from 40 actual assignments per class.

The transition analysis joins the same Masked action to all five rates in that context and uses each rate's original weight on **both** sides of the comparison. This is equivalent to multiplying the Masked numerator and denominator by five, since rates average one half in each context. It permits separate counts for transitions such as fallback to successful switch, and successful switch to an edit meeting neither target. The full transition sums must recover the marginal differences exactly. The five comparisons reuse one baseline answer.

Report both profiles, all projects, the two historical releases, the eight default changes and omission of the two projects with displayed doctests. The latter two sets have equal size and different membership. Joint scores are primary. Additional layers add the earlier 13 or 68 probes, three new [release inputs](../version_space/README.md), or the union of 71. A program failing both extensions loses credit only once. The direct tallies must equal the main scorer and both extended scorers.

## Offline commands

~~~sh
python3 -B -S -m unittest paper.astra_next.paired.test_compare
python3 -B -S -m paper.astra_next.paired
~~~

The first command uses synthetic grids including a policy that always fails delivery. The second requires sealed waves, reconciled primary results, the ledger and both auxiliary test reports. Use --write once to create results.json. The normal verification command checks its logical input hashes and all counts without executing generated files.
