# Sealed call and timing audit

27 frozen waves schedule **30,948 assignments** with at most **3,240,512 generated tokens**. The plans contain 12,858 distinct user prompts and 29,892 distinct wire requests. 672 repeat occurrences fall within waves and 384 cross wave boundaries. All remain in the budget.

These totals include 212 conditional assignments in modules_g, modules_t, capped at 195,648 generated tokens. The first call across these profiles must precede 2026-12-16T05:15:00+00:00.

**30,948 sealed calls** report 13,056,462 prompt tokens and 720,100 decoded tokens against a covered cap of 3,240,512. The service marked 19 as `length` and 30,929 as `stop`. 19 reached the decoding cap.

Across sealed calls the UTC span runs from 2026-12-15T09:55:39.957919+00:00 to 2026-12-16T05:48:22.159042+00:00. In Asia/Bishkek this is 2026-12-15T15:55:39.957919+06:00 to 2026-12-16T11:48:22.159042+06:00.

The 71,562.201 s span comprises 70,213.792 s inside recorded request intervals and 1,348.409 s between them. No recorded request intervals overlap. Monotonic client time totals 70,205.334 s with p50 1.291 s and p95 6.974 s.

Reported input plus output reaches or exceeds the context in 0 calls. Substituting the full output allowance gives 0. These checks cannot prove or rule out input truncation.

The service reports load 374.165 s over 30,948 calls, prefill 26,052.368 s over 30,948 calls, decode 43,113.870 s over 30,948 calls. These counters can omit calls.

Reported input counts differ in 0 of 1,056 exact requests with multiple receipts. The counters alone do not identify cache hits.

## Waves in freeze order

| Wave | Frozen UTC | Planned | Output cap | Unique requests | Sealed calls | Input | Decoded | Length | Client s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `cal_q` | 2026-12-15 09:55:29 | 48 | 12,800 | 48 | 48 | 6,780 | 359 | 0 | 29.199 |
| `cal_g` | 2026-12-15 09:55:29 | 48 | 12,800 | 48 | 48 | 6,828 | 564 | 0 | 76.239 |
| `screen_q` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 | 80 | 11,436 | 815 | 0 | 46.436 |
| `screen_g` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 | 80 | 11,516 | 975 | 0 | 120.734 |
| `screen_t` | 2026-12-15 10:03:10 | 80 | 25,088 | 80 | 80 | 9,756 | 1,295 | 0 | 179.385 |
| `panel_q` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 | 3,680 | 1,006,444 | 27,169 | 0 | 1,497.143 |
| `panel_g` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 | 3,680 | 1,009,484 | 36,800 | 0 | 3,630.589 |
| `panel_t` | 2026-12-15 10:11:56 | 3,680 | 117,760 | 3,456 | 3,680 | 929,164 | 36,796 | 0 | 4,434.836 |
| `transfer_t` | 2026-12-15 10:44:22 | 2,160 | 875,520 | 2,160 | 2,160 | 1,598,340 | 201,818 | 0 | 16,567.410 |
| `transfer_g` | 2026-12-15 10:44:23 | 2,160 | 875,520 | 2,160 | 2,160 | 1,631,280 | 202,516 | 0 | 14,422.858 |
| `clarify_t` | 2026-12-15 10:51:19 | 1,040 | 78,080 | 1,040 | 1,040 | 773,744 | 13,385 | 0 | 2,558.945 |
| `clarify_g` | 2026-12-15 10:51:19 | 1,040 | 78,080 | 1,040 | 1,040 | 786,570 | 16,910 | 0 | 2,371.549 |
| `authority_t` | 2026-12-15 10:52:31 | 304 | 9,728 | 304 | 304 | 141,744 | 3,102 | 0 | 679.899 |
| `authority_g` | 2026-12-15 10:52:31 | 304 | 9,728 | 304 | 304 | 143,468 | 3,040 | 0 | 563.759 |
| `forecast_t` | 2026-12-15 10:54:50 | 400 | 12,800 | 400 | 400 | 260,000 | 4,000 | 0 | 734.734 |
| `forecast_g` | 2026-12-15 10:54:50 | 400 | 12,800 | 400 | 400 | 266,020 | 3,091 | 0 | 529.682 |
| `priors_t` | 2026-12-15 11:01:19 | 480 | 15,360 | 480 | 480 | 283,464 | 5,646 | 0 | 1,276.364 |
| `priors_g` | 2026-12-15 11:01:19 | 480 | 15,360 | 480 | 480 | 288,768 | 4,800 | 0 | 955.714 |
| `cycle_q` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 | 768 | 239,168 | 5,495 | 0 | 337.197 |
| `cycle_g` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 | 768 | 239,936 | 7,680 | 0 | 764.549 |
| `cycle_t` | 2026-12-15 11:03:02 | 768 | 24,576 | 768 | 768 | 223,040 | 7,680 | 0 | 976.795 |
| `js_transfer_t` | 2026-12-15 11:13:08 | 560 | 152,320 | 560 | 560 | 202,488 | 12,291 | 0 | 1,382.212 |
| `js_transfer_g` | 2026-12-15 11:13:08 | 560 | 152,320 | 560 | 560 | 212,828 | 11,795 | 0 | 1,082.094 |
| `crossed_t` | 2026-12-15 11:25:03 | 3,584 | 114,688 | 3,584 | 3,584 | 1,216,832 | 41,587 | 0 | 6,630.254 |
| `crossed_g` | 2026-12-15 11:25:05 | 3,584 | 114,688 | 3,584 | 3,584 | 1,289,536 | 35,840 | 0 | 5,230.016 |
| `modules_t` | 2026-12-15 12:02:47 | 106 | 97,824 | 106 | 106 | 133,235 | 34,263 | 19 | 2,915.885 |
| `modules_g` | 2026-12-15 12:02:47 | 106 | 97,824 | 106 | 106 | 134,593 | 388 | 0 | 210.857 |

## Profile and version checks

- `g` uses `granite4:micro` with manifest `89962fcc7523…`, 13,210 assignments and a 1,536,544-token ceiling.
- `q` uses `qwen2.5-coder:1.5b` with manifest `d7372fd82851…`, 4,576 assignments and a 180,224-token ceiling.
- `t` uses `qwen3:4b-instruct-2507-q4_K_M` with manifest `0edcdef34593…`, 13,162 assignments and a 1,523,744-token ceiling.

The plans pin Ollama 0.35.0. Tags and local manifest digests cannot attest to the actual backend or reproducibility of each decode. Full identifiers appear in the JSON.

Recorded Python versions were 3.14.7. Service timings and token counters may reflect prefix caching. The client clock also covers request and reply handling. The [method](README.md) explains the differences.
