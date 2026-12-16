# Frozen call budgets

27 frozen waves schedule **30,948 assignments** with at most **3,240,512 generated tokens**. The plans contain 12,858 distinct user prompts and 29,892 distinct wire requests. 672 repeat occurrences fall within waves and 384 cross wave boundaries. All remain in the budget.

These totals include 212 conditional assignments in modules_g, modules_t, capped at 195,648 generated tokens. The first call across these profiles must precede 2026-12-16T05:15:00+00:00.

This view checks the plans alone. It makes no claim about dispatch or completion.

## Waves in freeze order

| Wave | Frozen UTC | Planned | Output cap | Unique requests |
|---|---|---:|---:|---:|
| `cal_q` | 2026-12-15 09:55:29 | 48 | 12,800 | 48 |
| `cal_g` | 2026-12-15 09:55:29 | 48 | 12,800 | 48 |
| `screen_q` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 |
| `screen_g` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 |
| `screen_t` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 |
| `panel_q` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 |
| `panel_g` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 |
| `panel_t` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 |
| `transfer_t` | 2026-12-15 10:44:22 | 2,160 | 875,520 | 2,160 |
| `transfer_g` | 2026-12-15 10:44:23 | 2,160 | 875,520 | 2,160 |
| `clarify_t` | 2026-12-15 10:51:19 | 1,040 | 78,080 | 1,040 |
| `clarify_g` | 2026-12-15 10:51:19 | 1,040 | 78,080 | 1,040 |
| `authority_t` | 2026-12-15 10:52:31 | 304 | 9,728 | 304 |
| `authority_g` | 2026-12-15 10:52:31 | 304 | 9,728 | 304 |
| `forecast_t` | 2026-12-15 10:54:50 | 400 | 12,800 | 400 |
| `forecast_g` | 2026-12-15 10:54:50 | 400 | 12,800 | 400 |
| `priors_t` | 2026-12-15 11:01:19 | 480 | 15,360 | 480 |
| `priors_g` | 2026-12-15 11:01:19 | 480 | 15,360 | 480 |
| `cycle_q` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 |
| `cycle_g` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 |
| `cycle_t` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 |
| `js_transfer_t` | 2026-12-15 11:13:08 | 560 | 152,320 | 560 |
| `js_transfer_g` | 2026-12-15 11:13:08 | 560 | 152,320 | 560 |
| `crossed_t` | 2026-12-15 11:25:03 | 3,584 | 114,688 | 3,584 |
| `crossed_g` | 2026-12-15 11:25:05 | 3,584 | 114,688 | 3,584 |
| `modules_t` | 2026-12-15 12:02:47 | 106 | 97,824 | 106 |
| `modules_g` | 2026-12-15 12:02:47 | 106 | 97,824 | 106 |

## Profile and version checks

- `g` uses `granite4:micro` with manifest `89962fcc7523…`, 13,210 assignments and a 1,536,544-token ceiling.
- `q` uses `qwen2.5-coder:1.5b` with manifest `d7372fd82851…`, 4,576 assignments and a 180,224-token ceiling.
- `t` uses `qwen3:4b-instruct-2507-q4_K_M` with manifest `0edcdef34593…`, 13,162 assignments and a 1,523,744-token ceiling.

The plans pin Ollama 0.35.0. Tags and local manifest digests cannot attest to the actual backend or reproducibility of each decode. Full identifiers appear in the JSON.
