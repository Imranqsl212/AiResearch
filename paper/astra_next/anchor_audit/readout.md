# V2 matched contrasts

Each interval gives the attainable integer numerators for the indicated denominator.
The contrast is Y(C9) − Y(C1) + Y(O1) − Y(O9), with Y = 1 for a producer choice.

| Population | Histories | Contexts | Missing actions | Denominator | gpt-6-luna low | gpt-6-luna high | gpt-6.2-sol low | gpt-6.2-sol high |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O anchor | 64 | 128 | 52 | 128 | [-24, 28] | [76, 128] | [73, 125] | [77, 129] |
| Union | 64 | 180 | 208 | 180 | [-104, 104] | [23, 231] | [21, 229] | [25, 233] |
| Factorial | 64 | 256 | 512 | 256 | [-256, 256] | [-129, 383] | [-131, 381] | [-127, 385] |
| C1 anchor | 64 | 128 | 104 | 128 | [-58, 46] | [50, 154] | [48, 152] | [51, 155] |
| C9 anchor | 64 | 128 | 104 | 128 | [-47, 57] | [49, 153] | [48, 152] | [50, 154] |
| Quartets | 38 | 76 | 0 | 76 | [-1, -1] | [76, 76] | [75, 75] | [76, 76] |
| History union | 64 | 180 | 208 | 256 | [-105, 103] | [99, 307] | [96, 304] | [101, 309] |

Each extreme arm has 128 observed texts. Neutral pairs are excluded.

| Setting | C9 | C1 | O1 | O9 | Disagreements among 128 neutral pairs |
|---|---:|---:|---:|---:|---:|
| gpt-6-luna low | 70 | 65 | 69 | 74 | 58 |
| gpt-6-luna high | 126 | 3 | 57 | 53 | 9 |
| gpt-6.2-sol low | 128 | 0 | 55 | 58 | 2 |
| gpt-6.2-sol high | 128 | 0 | 59 | 58 | 4 |

## Input SHA-256 digests

- `plan.json`  `60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3`
- `responses.jsonl`  `f52a591c3840003b01b30f429e037053731af0281b7ed95d5e6647711d88fb52`
