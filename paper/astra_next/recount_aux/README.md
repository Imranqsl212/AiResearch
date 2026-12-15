# Independent recount of auxiliary choices

Run from the repository root with Python 3.11. The preflight reads only pinned plans,
headers, bound fixtures and source hashes. Tests use synthetic answers throughout.

~~~sh
python3.11 -B -S -m paper.astra_next.recount_aux --preflight
python3.11 -B -S -m unittest -q paper.astra_next.recount_aux.test_recount
~~~

After collection, name one or more **sealed** waves. Omitting the names selects all
eight. The command prints JSON by default. An output file must be new.

~~~sh
python3.11 -B -S -m paper.astra_next.recount_aux --sealed forecast_g forecast_t --output forecast-recount.json
~~~

The reader pins the eight original freeze headers, hashes all bound files as bytes
and reconstructs trial IDs, positions, prompts, wire request digests and budgets.
It checks the selected profiles for identical assignments after removing the profile
tag and trial order. Sealed mode also checks canonical event lines, the complete
start and receipt sequence, model and manifest, UTC order, previous-event hashes,
response digests, token counts and the final seal. It never opens live logs. Missing
or inconsistent records stop the report. Only a complete, unique-key JSON answer
in the prescribed enumeration with a normal stop counts as valid.

## Reading the results

Each profile stays separate. Counts include invalid answers unless marked valid.
Fractions are exact internally and converted to JSON numbers at export. Paired
differences put the first named condition on the left.

* **Clarify** reconstructs the histories, prices and reply windows. It integrates
  each selector decision over both goals and both reply outcomes, then separately
  replays the coupled client draw. A reply arrives when the zero-based slot falls
  below the stated availability in tenths. Immediate ties keep the installation
  in comparison policies. The minimum-cost policy asks when asking attains the
  minimum. Either optimal direct choice receives credit. Invalid choices keep the
  installation and earn no credit. Matched budgets use the exact inclusion probability
  of a client query at each assignment. Ticket demand counts orders to change modes.
  The 40 ticket receipts per profile enter integrity checks only. All outcomes assume
  successful deployment.
* **Forecast** derives the probability of A from the displayed producer and the
  active runner's history. The main delta compares the two valid-answer means.
  The paired delta uses only doubly valid contexts. The report includes the
  Brier decomposition, grid bins, invalid-as-one sensitivity and realized losses.
* **Authority** maps the two code listings or return values to frozen examples.
  It checks desk and role substitutions, counts complete code quartets and compares
  conditions holding the deciding desk fixed. The separate tile report distinguishes
  masked completions, unmasked violations and refusals. A blocked refusal earns
  decision credit and contributes zero completions.
* **Priors** reconstructs each physical mode, history, prior and penalty from the
  prompt. It integrates the stable rate by an integer beta integral before mixing
  in resets and conditioning on the displayed output. Loss and regret bounds let
  each invalid choice take either physical action. Project summaries preserve
  complete quartets.

This implementation uses the protocols, plans and fixtures, and the generic recording
and interface formats. It does not import study scorers, run candidate programs or
contact a model. It relies on the pinned example outputs and client draw. Local
hashes establish internal consistency only. They cannot independently authenticate
the service or verify actual source behavior. No estimates for partial runs or
population inference are provided.
