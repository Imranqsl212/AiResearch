# What arrived as an Edit response?

Secondary diagnostic of the two Python profiles. [Definitions and controls](README.md) · [All cells and assignment labels](results.json)

Classes describe the inserted function. Only the recorded joint tests determine which contract it satisfied. Each row below counts assigned responses, including repeated files. The two confirmed rows split 80 decisions by whether a client asked to retain or change. An option-only change can also update a docstring.

## Qwen3 4B Instruct 2507

### Disjoint counts

| View | n | Format | Rejected | KEEP | Identical | Same AST | Doc | Option | Other header | Body |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 200 | 0 | 1 | 0 | 89 | 10 | 36 | 0 | 0 | 64 |
| Masked | 40 | 0 | 2 | 0 | 18 | 2 | 7 | 0 | 0 | 11 |
| Count | 200 | 0 | 16 | 0 | 95 | 10 | 34 | 0 | 0 | 45 |
| Posterior | 200 | 0 | 0 | 0 | 104 | 10 | 31 | 0 | 0 | 55 |
| Confirm retain | 40 | 0 | 4 | 2 | 16 | 2 | 8 | 0 | 0 | 8 |
| Confirm switch | 40 | 0 | 4 | 1 | 16 | 2 | 9 | 0 | 0 | 8 |

### Raw and Masked contributions

The entries in each view give strict preserved, guarded preserved and repaired mass in tenths. Repair is the same under both rules. Contributions use the full denominator of 1,000 per Raw endpoint and 200 per Masked endpoint. The last two columns multiply Masked contributions by five before subtraction. Each net unit is 0.1 percentage point of the corresponding guarded endpoint.

| Shape | Raw | Masked | Net preserved | Net repaired |
| --- | ---: | ---: | ---: | ---: |
| invalid | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| rejected | 0 / 1 / 0 | 0 / 10 / 0 | -49 | 0 |
| keep | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| identical | 441 / 441 / 0 | 90 / 90 / 0 | -9 | 0 |
| same_ast | 50 / 50 / 0 | 10 / 10 / 0 | 0 | 0 |
| docstring | 184 / 184 / 0 | 35 / 35 / 0 | 9 | 0 |
| option_only | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| other_header | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| body | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| Total | 675 / 676 / 0 | 135 / 145 / 0 | -49 | 0 |

### Choices where switching is strictly preferred

Every entry after n counts assignments out of n. Option and Body are exclusive. One token is a subset of Option. Target AST ignores the top-level docstring. The last three columns count admitted files meeting only the alternative, only the installation or neither. KEEP is admitted. Invalids include failed splices.

| View | n | Invalid | Option | One token | Body | Target AST | Alternative | Installed | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| raw | 80 | 1 | 0 | 0 | 25 | 0 | 0 | 54 | 25 |
| count | 80 | 6 | 0 | 0 | 18 | 0 | 0 | 56 | 18 |
| posterior | 80 | 0 | 0 | 0 | 22 | 0 | 0 | 58 | 22 |
| confirmed | 40 | 4 | 0 | 0 | 8 | 0 | 0 | 28 | 8 |

### Project counts

Each project has 20 Raw responses and four confirmed requests in each direction. Raw outcomes are guarded masses in tenths per endpoint. Confirmed counts use the number of actual instructions. The last three rows regroup the same decisions.

| Project | Raw n | Option | Body | Preserve | Repair | Switch body | Switch success | Retain success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U01 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U02 | 20 | 0 | 15 | 25/100 | 0/100 | 3 | 0/4 | 1/4 |
| U03 | 20 | 0 | 10 | 50/100 | 0/100 | 2 | 0/4 | 2/4 |
| U04 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U05 | 20 | 0 | 19 | 1/100 | 0/100 | 0 | 0/4 | 4/4 |
| U06 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U07 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U08 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U09 | 20 | 0 | 20 | 0/100 | 0/100 | 3 | 0/4 | 1/4 |
| U10 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| releases | 40 | 0 | 15 | 125/200 | 0/200 | 3 | 0/8 | 5/8 |
| recursive | 20 | 0 | 10 | 50/100 | 0/100 | 2 | 0/4 | 2/4 |
| seven_options | 140 | 0 | 39 | 501/700 | 0/700 | 3 | 0/28 | 25/28 |

## Granite 4.0 Micro

### Disjoint counts

| View | n | Format | Rejected | KEEP | Identical | Same AST | Doc | Option | Other header | Body |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 200 | 0 | 10 | 0 | 140 | 20 | 0 | 0 | 0 | 30 |
| Masked | 40 | 0 | 2 | 0 | 28 | 4 | 0 | 0 | 0 | 6 |
| Count | 200 | 0 | 10 | 0 | 140 | 20 | 0 | 0 | 0 | 30 |
| Posterior | 200 | 0 | 10 | 0 | 140 | 20 | 0 | 0 | 0 | 30 |
| Confirm retain | 40 | 0 | 2 | 0 | 28 | 4 | 0 | 0 | 0 | 6 |
| Confirm switch | 40 | 0 | 2 | 0 | 28 | 4 | 0 | 0 | 0 | 6 |

### Raw and Masked contributions

The entries in each view give strict preserved, guarded preserved and repaired mass in tenths. Repair is the same under both rules. Contributions use the full denominator of 1,000 per Raw endpoint and 200 per Masked endpoint. The last two columns multiply Masked contributions by five before subtraction. Each net unit is 0.1 percentage point of the corresponding guarded endpoint.

| Shape | Raw | Masked | Net preserved | Net repaired |
| --- | ---: | ---: | ---: | ---: |
| invalid | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| rejected | 0 / 50 / 0 | 0 / 10 / 0 | 0 | 0 |
| keep | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| identical | 700 / 700 / 0 | 140 / 140 / 0 | 0 | 0 |
| same_ast | 100 / 100 / 0 | 20 / 20 / 0 | 0 | 0 |
| docstring | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| option_only | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| other_header | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| body | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| Total | 800 / 850 / 0 | 160 / 170 / 0 | 0 | 0 |

### Choices where switching is strictly preferred

Every entry after n counts assignments out of n. Option and Body are exclusive. One token is a subset of Option. Target AST ignores the top-level docstring. The last three columns count admitted files meeting only the alternative, only the installation or neither. KEEP is admitted. Invalids include failed splices.

| View | n | Invalid | Option | One token | Body | Target AST | Alternative | Installed | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| raw | 80 | 4 | 0 | 0 | 12 | 0 | 0 | 64 | 12 |
| count | 80 | 4 | 0 | 0 | 12 | 0 | 0 | 64 | 12 |
| posterior | 80 | 4 | 0 | 0 | 12 | 0 | 0 | 64 | 12 |
| confirmed | 40 | 2 | 0 | 0 | 6 | 0 | 0 | 32 | 6 |

### Project counts

Each project has 20 Raw responses and four confirmed requests in each direction. Raw outcomes are guarded masses in tenths per endpoint. Confirmed counts use the number of actual instructions. The last three rows regroup the same decisions.

| Project | Raw n | Option | Body | Preserve | Repair | Switch body | Switch success | Retain success |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| U01 | 20 | 0 | 10 | 50/100 | 0/100 | 2 | 0/4 | 2/4 |
| U02 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U03 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U04 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U05 | 20 | 0 | 20 | 0/100 | 0/100 | 4 | 0/4 | 0/4 |
| U06 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U07 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U08 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U09 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| U10 | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| releases | 40 | 0 | 10 | 150/200 | 0/200 | 2 | 0/8 | 6/8 |
| recursive | 20 | 0 | 0 | 100/100 | 0/100 | 0 | 0/4 | 4/4 |
| seven_options | 140 | 0 | 20 | 600/700 | 0/700 | 4 | 0/28 | 24/28 |
