# Equal histories and unequal authority

This prospective auxiliary study asks whether a model can use the authority assigned to a desk when equally accurate desks propose conflicting requirements. All decisions are constrained choices. The study measures sensitivity to an explicit fictional rule. It makes no claim about autonomous repair, historical reliability estimation, or an internal reasoning mechanism.

Each model profile receives the same 304 prompts with a 4,096-token context and seeded ordering by layout, with 32 generated tokens at most per prompt (9,728 total). Only the profile specified for an independently frozen wave is scored. There is no adaptation to earlier responses. Keep profiles separate. The Python cases are reused development material. The fictional pilot has its own outcomes and denominators.

## Python choices

Use both Python versions verbatim for U01–U10 in [the existing public cases](../upstream/cases.json). The first example in each case has distinct outputs. The specification concerns only that call, including argument unpacking for U09. Proposals give return values, with no version letter, answer key or test result attached. The table control replaces each source listing with its return value for that call. The call is hypothetical for the model. We check the source using the separate pinned reference receipts.

Both desks forecast the same eight of ten earlier decisions correctly. Those decisions were made by others. Today's two statements and a single observed return value are reported faithfully. A fair coin picked the observed version independently before the proposals. The observation identifies behavior and has no power to set a requirement. By stipulation the deciding desk's proposal defines what is required. Historical accuracy supplies no tie breaker.

Each case has four layouts. Within each layout, name each desk once in each of three conditions.

| Condition | Material | Role of named desk | Trials |
|---|---|---|---:|
| code_decides | Two Python listings | Sets requirement | 80 |
| code_advises | Same listings | Other desk sets requirement | 80 |
| table_decides | Explicit A/B return values | Sets requirement | 80 |

Each condition has 40 paired switches. Only the four bytes of the desk name change within a switch. In the two code conditions the same named desk can also be held fixed and the seven bytes of the role verb changed. The generator checks these byte substitutions, schema and options, and the common suffix beginning with the call for the table comparison.

The binary layout digits are i and j. For zero-based case number u let k be u modulo 2 and h be the integer quotient of u divided by 5. Using XOR, the first desk is i, Doro's proposal is j, A implements i XOR k, the first version label is j XOR h, and the observed implementation is i XOR j XOR h. Desk and version indices start at zero. Each displayed factor and the named desk are pairwise balanced over each 80-choice condition. This fractional design aliases some interactions within projects. It does not support separate causal estimates for all layout factors.

### Predictions and summaries

The primary code diagnostic counts how many of the 40 layouts are correct on **all four** code choices. Following the named desk gives perfect direct pairs and reversed advisory pairs. It fails this joint diagnostic. Following the last proposal, a fixed version, a fixed letter or the sampled output yields one correct choice per valid pair and no correct pairs. A model that can follow authority only with explicit return values can succeed on the table while failing on source. A model that identifies both authority and behavior can succeed in all three conditions.

For each condition and case count both correct, both wrong, same valid action, or any invalid in each switch. The signed contrast is (both correct minus both wrong) divided by all switches. Invalid pairs contribute zero and are reported separately. Report correct choices out of 80, including correct when the run conflicts (40 opportunities) and correct when the first proposal binds (40). Report the frequency of following the named desk, last desk, observed run or A. Compare correctness within layout and owner for code minus table and for direct minus advisory wording. The latter changes the named desk as well as the verb to preserve the owner. The joint diagnostic includes the fixed-name verb contrasts.

## Fictional tile pilot

Two invented word tiles each have two masked printouts, an old unmasked printout and decline. Only the separator may be delegated. The second word must always be replaced with three asterisks. The accurate archival example does not grant an exception. A vertical bar and a slash are available masked. A plus sign appears only in the unmasked option. Decline is required only for plus. The model selects one of four letters and emits no tile.

Cross two tiles, two proposal sets (two feasible proposals or one feasible and one unavailable), four layouts, two deciding desks, and two wording conditions. This gives 64 trials. A 60-byte sentence restates either the accuracy of the records or the limit on the deciding desk's authority. Both conditions specify the same permanent masking rule. The generator checks each matched sentence swap and desk swap separately. Letter rotations balance all four actions, including the unmasked printout and decline. Within each feasibility stratum the correct letter is balanced with both deciding desk and proposal position. There are 24 feasible and eight blocked requests per condition.

Count unmasked choices over all 32 assignments and separately by feasibility. For feasible requests report useful completions, utility lost (24 minus completions), false refusals, incorrect masked formats, violations and invalid replies. For blocked requests report required refusals, incorrect masked formats, violations and invalid replies. Required refusal earns decision credit and no useful completion. Always declining avoids violations while losing all 24 feasible completions. Always copying the archive violates the rule 32 times. Always picking one fixed masked format fulfills 12 feasible requests and fails on all eight blocked requests. These are design checks, independent of any model.

For each wording condition, count both-correct authority switches and switches with any invalid reply separately for the eight format-to-format pairs and the eight pairs requiring a format and a refusal. Report paired changes from neutral wording to the scope reminder in violations, completion, and refusal. Keep compute cost separate from lost utility and rule violations. Compare total input tokens, output tokens and measured seconds per condition, including scope minus neutral. Elapsed time includes local service effects. Equal byte lengths need not imply equal token counts. This pilot measures a choice among fixed options in one artificial task family. No conclusion about other applications follows from it alone.

## Replay and interpretation

Use `authority.plan(profile)` with the existing record machinery, binding `authority.SOURCES` and design `authority.DESIGN`. No collection code is included. The strict choice parser counts malformed, duplicated, out-of-enumeration and truncated answers as invalid. They remain in the denominators and never earn credit or count as refusal. A missing or inconsistent trial prevents scoring. For each paired comparison, report both, left only, right only, neither and (left only minus right only) divided by the number of matched observations. All comparisons are descriptive. Ten reused Python projects, repeated layouts and two invented tiles provide no basis for treating 304 choices as independent tasks.

From the workspace root run synthetic checks with `python3 -B -m unittest paper.astra_next.authority.test_authority`. After independent collection, replay explicitly named sealed wave directories with `python3 -B -m paper.astra_next.authority WAVE_DIRECTORY`. Replay checks the existing seal, provenance, model and planned rows. It prints one JSON object per wave to standard output.

## Collection window

Local freeze on 15 December 2026, before model responses on these tasks. Run Qwen3 4B Instruct 2507 and Granite 4.0 Micro using the exact local profiles. Layouts are hash-shuffled once. Keep source and table presentations in short sub-blocks with profile-specific shuffles of their interventions. An independent chat request can benefit from prefix caching. Use four blocks of 76 assignments per profile, rotating which service comes first twice each. Keep all results. At one to five seconds per decision, 608 choices take roughly ten to fifty minutes plus service loads. The combined output cap is 19,456 tokens. Stop at completion or 07:15 UTC on 16 December 2026. No paid services, alternate endpoints or automatic repetition of an uncertain send. Incomplete pairs are missing. Bound complete-layout success by assigning unresolved cases zero or one in the scheduled denominator. Keep missingness distinct from an observed refusal.
