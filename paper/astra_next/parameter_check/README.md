# Independent check of the paired decision bounds

Run from the repository root with Python 3.10 or later. The first two commands emit JSON to standard output. The last uses synthetic data only.

```sh
python3 -IBS paper/astra_next/parameter_check/check.py
python3 -IBS paper/astra_next/parameter_check/check.py --mix
python3 -IBS paper/astra_next/parameter_check/check.py --self-test
```

The verifier reads [the protocol](../priors/PROTOCOL.md), [the pinned cases](../upstream/cases.json) and four files in each of `runs/priors_t` and `runs/priors_g` (`freeze.json`, `seal.json`, `plan.jsonl.gz` and `events.jsonl.gz`). It checks the seals, ordered receipts, valid answers, arm changes and renamings. It matches the prompt's contracts, installed text, arguments and output to the cases without running any case code. It computes conditional costs from the prompt, using integer beta integrals for rule S. No study package or saved result is loaded.

Each pair has a separate fitted decision rule. The reader knows the common prompt, naming and two possible arms. It also sees nothing (`none`), the parsed `letter`, the complete `response` string including whitespace, or the changing `byte`. The verifier enumerates action pairs, requiring identical actions for identical observations. These post hoc limits describe the observed pairs. They do not measure the model's own accuracy or predict future replies.

For each profile (`t`, `g`), see `pooled` and `families`. The default `regimes` give minimum summed conditional loss as a fraction string, maximum optimal decisions and pairs with distinct signals. Every pair has opposite strict optima. The `both` counts require changes in both namings of a quartet. The `rename` counts compare letters across namings with the arm fixed.

With `--mix`, every pair receives equal weight and arm 1 has a common probability `t` strictly between zero and one. Let `a` and `b` be the absolute differences in action costs on arms 0 and 1. The gain from seeing the byte is `min((1-t)a, t b)` per pair. A distinct signal recovers that whole gain, while an identical signal recovers zero. Each `letter` and `response` result gives the minimum and maximum ratio of summed gains to summed byte gains. Checking all switches `t = a/(a+b)` is exact. Between switches this ratio of affine functions is monotone or constant, and it is constant on the first and last intervals.
