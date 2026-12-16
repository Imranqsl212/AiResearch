# Which observation would verify a requested change?

This analysis revisits a previously inspected panel. [Its design](../../astra_next/runtime_pairs/plan.md) and the [original comparisons](../../astra_next/runtime_pairs/README.md) were available when we wrote the questions below. The distinction between a requested binding and a matching behavior motivated this extension. We also knew the examples by package, including Click. Neither selection nor analysis was blind.

## Two possible test oracles

For each input on each released base, compare the recorded observation from an omitted argument to the two observations obtained by setting the argument explicitly on that same base. Repeat for the one-default edit. A local behavioral check can distinguish the two requests on this probe only if the two explicit settings differ. In addition, check that omission in each file reproduces its intended explicit setting in the unedited file. Check the stability of *both* overrides as in the original protocol.

A second test oracle is the observed omission on the other release. Compare this to the unedited and edited omissions. There are four possibilities. The target can be matched by only the edit, only the original, both, or neither. The first two outcomes distinguish the files. Only the first supports a request to copy the other binding. The last two give the same pass/fail result for opposing actions. A failure of the edit may indicate differences elsewhere in the releases. Matching does not identify the cause of a difference.

Use all 24 inputs and disclose failures. Tabulate the original direction-specific comparisons only on inputs with all 12 binding traces and two returning release omissions. Give the fully traced exception separately. Count distinct input-direction pairs and summarize the same comparisons after requiring agreement on *all* returning inputs for a given package and direction. These checks supply examples of how a test can discriminate between actions. They cannot establish that an omitted call and an override behave identically in general.

## Join to the recorded decisions

The model saw one installed base per package. Restrict the join to that base, the same two labelings and a direct change request. Verify both selected destinations against the corresponding source digests. For each complete input, ask whether both change replies select the intended file and whether the chosen file in both presentations would match the alternative release observation with stable overrides. Separately require all four explicit orders to pass, including the two preservation controls. An invalid answer has no destination. Include both complete model families and both original interfaces. An input contributes once per model and interface. Labelings, directions and repeated uses of a shared call add no independent runtime observations.

This is a retrospective composition of fixed records. No prompt asks for runtime equivalence. No model-generated code enters the caller. The experiment cannot estimate the rate of faulty dependency migrations or the effect of showing execution evidence to a programmer.
