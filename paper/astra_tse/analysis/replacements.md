# Sensitivity to changing individual replies

## Question and status

Each prompt was sent once. The frequency with which its answer would change on a new run is unknown. An exact zero can be sensitive to a single different answer even when the contrast between two tasks is large. How many *targeted* replacements would it take to match a fixed explicit score?

This check is retrospective. The aggregate counts were known. A first inspection of the [installation table](../results/projects.csv) also showed five Qwen3 letter sites with three of four optimal inferences, 49 with two and six with one. We knew the 95-replacement result when writing this note. The calculation is a property of the stored decisions and the scoring rule. It supplies no extra model calls or statistical test.

## Replacement rule

Within each complete series, hold every site, prompt, label, target, parser and explicit response fixed. Allow one visible inference reply at a time to be replaced by a valid answer of our choice. Either binding has an admissible answer in both reply formats. Replacing an invalid reply costs one, as does switching a valid answer. The masked control enters no endpoint here. No change is actually made to the archive.

The units are individual prompts, pairs under one labeling, and installations with both labelings. For a given endpoint these units do not overlap. For each unit, count the original replies that fail its scoring rule. Success requires replacing all those replies, and replacing them with optimal answers suffices. To achieve at least k successful units, sort the costs from smallest to largest and add the first k. Any other selection can be reduced to this one by swapping out more expensive units. A prefix includes original successes at zero cost. The three minimizations are separate. A set optimal for one endpoint need not be optimal for another.

[Replacement costs](../results/replacements.csv) list one row per installation in increasing cost order, with case identifier breaking ties. A cost is four minus the number of optimal inferences. The cumulative sum is the minimum number of replacements needed for at least that many successes. [The summary](../results/replacements.json) gives all three cost curves for every complete series. The first element of each curve concerns zero required successes.

## Limits

This calculation favors inference by placing every intervention exactly where it helps. A rerun could change correct answers too. A change to the runtime or prompt generator could affect many records together. No independence assumption is made about those changes.

A separate stress test asks how many **explicit** replies would need to become incorrect before an interface fails the control. Each margin contains 120 requests with 90 successes required. For a passing series, changing enough correct replies on the weaker margin to leave 89 is both necessary and sufficient. A series already failing has cost zero. Losing qualification would remove support for describing a failure as selective even if the numerical gap stayed large.
