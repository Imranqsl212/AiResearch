# Independent check of the three-factor design

Only the public [earlier plans](../priors/PROTOCOL.md), [new plans](../pivots/PROTOCOL.md) and [ten cases](../upstream/cases.json) enter the calculation. The checker reconstructs the displayed contract order, letter assignment, installation, arguments, result, history, prior and costs before comparing metadata. It never imports a displayed program. I first reproduced the earlier ceiling and eight-field rule from the prompt design, then checked the rule against the published source.

## Design results per profile

| Measure | Earlier | New |
|---|---:|---:|
| Assignments | 480 | 960 |
| Distinct eight-field inputs | 76 | 76 |
| Inputs with conflicting optimal answers | 4 | 36 |
| Exact maximum correct using those fields | 460 | 720 |
| Perfect groups for the explicit rule | 110/120 quartets | 0/60 blocks |
| Single-byte policy contrasts | 240 | 480 |
| Four-byte label renamings | 240 | 480 |

Group by the eight printed inputs. Within each group a fixed answer can earn at most the more frequent optimal letter's count. Summing these maxima gives the ceilings. A rule attaining them keeps when the regression price rises to eight and switches at two. It switches when the missed-repair price rises to eight and keeps at two. At equal costs it keeps on a half prior. Otherwise it chooses the less probable prior mode under D with $k=5$ or under S with $k=1,h=4$, and the more probable mode elsewhere. It uses the installation letter, letter named in the prior, prior, two prices, rule, $k$ and $h$.

All 20 earlier mistakes occur in the half-prior arm. At least 20 mistakes there are unavoidable for any such rule. Each quartet has two half-prior rows, forcing at least ten imperfect quartets. The new rule scores 120/160 per family. Always keeping, always following the producer or choosing a fixed letter each scores 480/960. Following the producer above five and opposing it below five scores 720/960. The block's constant choice C also scores 720/960. This last benchmark receives C even on neutral-prior rows.

The separate [batch reader](batch.py) uses one more feature, the combined contract length. On half-prior rows it gets the minority letter from unequal-prior neighbors with the same installation, reference and width. It needs all questions without answers. Its score is 480/480 on the earlier schedule and 720/960 on the crossed one. The [independent tokenizer audit](bpe.md) also checks every plain-message count with the pinned GGUF layers.

## Independent targets and ceilings

For D, use the recounted proportion of ones. For S, the likelihood integral for the ordered history has exponents $a=k+n-1$ and $b=k+9-n$ at $n$ matches. Dividing the one-success extension's integral by the history integral gives the retained rate, using $I(a,b)=a!b!/(a+b+1)!$. Mix with chance according to the printed retention probability. Weight each possible requested mode by its printed prior and the resulting likelihood of the displayed result. For either deployment, charge only the opposite request at the relevant printed price. All minima are strict.

For each naming independently the target is constant on one arm. On the other arm the higher count favors the producer and the lower count favors its opposite. Each factor therefore flips two of four edges. The 480 producer contrasts change only the exact returned JSON. The 480 history contrasts change only the indicators and truthful count. Each new history reverses the earlier string for that project and count. The two sets of prompts are disjoint.

The checker enumerates Boolean truth tables by combining any two shallower tables on a chosen factor. Depths zero through three realize 2, 8, 62 and 256 distinct tables. Every target has Hamming distance exactly two from the nearest depth-two table. This permits different adaptive policies in every cube. Hence the ceiling under that information restriction is 6/8 or 720/960 per profile.

**Sensitivity to extra information.** In 96 of 120 cubes the UTF-8 prompt length alone distinguishes the two producers within the cube. Only U03 and U06 have equal-length JSON results. Giving the reader this length for free, with separate calibration in each cube, increases the two-read ceiling to $96(8)+24(6)=912$ of 960. This extra calculation was chosen while inspecting the prompts. It illustrates the importance of counting a length cue as information about a factor. It supplies no evidence that a model used the cue or had the requisite calibration.

## Replay and later scoring

Run the public checks and synthetic tests from the repository root with Python 3.11 or newer.

```sh
python3 -I -B -S paper/astra_next/pivot_audit/design.py
python3 -I -B -S paper/astra_next/pivot_audit/batch.py
python3 -I -B -S paper/astra_next/pivot_audit/bpe.py --self-test
python3 -I -B -S paper/astra_next/pivot_audit/test_pivot.py -q
```

The [scorer](scored.py) has no event reader. After all four waves seal, the caller can pass a dictionary keyed by `priors_g`, `priors_t`, `pivot_g` and `pivot_t`. Values are already validated `(header, ordered_pairs)` from the trial ledger. For each trial an ordered pair contains the plan row and final receipt.

```python
from paper.astra_next.pivot_audit import design, scored
reports = scored.audit(sealed)
```

- Each report has `total`, `family`, `project`, `installation` and `edges`. Earlier reports include exact mean loss and regret bounds. New reports add `favored`, `arms`, `baselines` and `cubes`. Cube keys end in the printed letters for physical modes zero and one, in that order.
- Edge signs encode the physical modes as zero and one, subtracting the first decision from the second. Directions run from arm zero to one, producer zero to one, low count to high count or AB to BA. The signed statistic is both-correct minus both-reversed divided by all edges in the stratum. Absent counts are zero.
- Invalid answers earn no credit. Distance to a depth-two rule is evaluated only on valid actions. Zero valid actions therefore also give zero distance.
- For a caller-validated prefix, `scored.prefix(design.load()[wave], pairs)[1]` returns coverage and the minimum and maximum possible numbers of perfect groups. Only unobserved decisions vary in these bounds.
