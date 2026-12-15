# A single global bit changes the reissue result

**Two short rules reproduce both sets of repeated choices without reading the programs or the requests.** Imitation uses only the profile and the ten letters in the active runner’s executed row. We chose these rules after inspecting the answers in the [two selected Go CSV contexts](../reissue/PROTOCOL.md). This analysis uses no additional model calls.

| Context | Trigger on the executed row | On trigger | Otherwise | Original choices matched | Reissue choices matched | Lower-risk choices on original rows |
|---|---|---|---|---:|---:|---:|
| Granite C35/00 | Starts with BBBB and at least seven letters are the same | B | A | 60/60 | 76/76 | 30/60 |
| Qwen3 C35/01 | Starts with B and at least nine letters are the same | A | B | 60/60 | 54/54 | 32/60 |

The first digit after the slash indexes the installation and the second indexes the producer. Count equal letters anywhere in the row. For instance, BBBBABBBAA contains seven Bs and starts with four Bs. This triggers the Granite rule. The predicted action for each row is a literal letter. Only the evaluation uses the known producer and the number of agreements with the request row.

The reissued prompts cover 20 distinct original histories for Granite and 22 for Qwen3. Replaying identical choices on those same histories adds no independent test of the fitted exception rules on unseen rows.

## One additional bit for both profiles

The [restricted test](../reissue_check/README.md) allows a decision tree to read at most four individual positions. A prediction rule can learn the answers for the 60 original histories in advance. It must predict the answer for the current draw using those reads alone. Each execution letter is equivalent to one agreement bit within a fixed context. With that input restriction both full sets of original answers require depth five.

Now give both rules the **same** extra bit. Are at least seven of the ten executed letters identical? This operation can require processing all ten letters. Treating the bit as free changes the access model. When the bit is false, predict the ordinary answer (Granite A, Qwen3 B). When true, use these tests in display order, counting from one.

* For Granite read position 5. If it is A, return B when 3 and 4 are both B. If it is B, return B when 1 and 2 are both B. Return A otherwise.
* For Qwen3 return B unless position 1 is B. Then read position 2. If it is A, return A when 4 and 7 are both A. If it is B, return A when 3 is B and 5 is A. Return B otherwise.

These trees recover the same 60 choices per profile as the simpler rules in the table. The minimum residual depths are three and four. To verify optimality, a set of rows with a single label costs zero. For other sets, try every column that splits the rows, take the larger child depth plus one and minimize across columns. With a free bit, solve the two subsets separately and take the larger depth. No causal interpretation follows. The [four-position probability bounds](../reissue/PROTOCOL.md) still apply under their original conditions.

## How fragile is the fit?

We defined a family after inspecting the rare responses. A rule thresholds the leading run of a specified letter at 0–10 positions and the count of the more frequent letter at 5, 7 or 9. It chooses one letter on meeting both thresholds and the other otherwise. This gives 132 parameter combinations including constant responses. They induce 52 distinct answer vectors on the Granite block and 48 on the Qwen3 block. Exactly one parameter combination fits each block in full.

For each of 30 folds, omit a row and its letterwise complement. Retain all rules fitting the other 58 choices. They uniquely determine 58/60 held-out labels for Granite and 59/60 for Qwen3. Granite rows 6 and 22 and Qwen3 row 57 remain ambiguous. This tests sensitivity within a family constructed from the entire sample. The [earlier shortcut analysis](../shortcuts/README.md) examines prespecified string features separately.

We also transferred just the trigger to the other 15 Raw contexts per profile. Grant both predictors the most frequent response letter in each new context. One predicts it always. The other predicts the opposite letter on the trigger. On those contexts, these exceptions **reduce** agreement with Granite from 837/900 to 811/900 and with Qwen3 from 874/900 to 852/900. The baseline uses the observed majority in every block. The orientation is an oracle aid and does not model prediction on a fresh task. These comparisons demonstrate how little the perfect fit in the selected contexts establishes about behavior elsewhere.

## Verification

Run from the repository or extracted review root. Both commands work offline with Python 3.10 or later.

~~~sh
python3 -I -B -S paper/astra_next/global_read/check.py
python3 -B -S -m unittest paper.astra_next.global_read.test_global_read
~~~

The [checker](check.py) pins all four seals, reads the visible execution rows from the archived prompts and compares the predictions to recorded choices. It imports no study code. The [tests](test_global_read.py) also enforce the individual read limits over all 1,024 binary strings of length ten.
