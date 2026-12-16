# A fresh challenge to a four-position explanation

15 December 2026. Local prospective test conditional on the closed 60-history panel. We have seen the earlier choices and designed this test because of them. It uses only subsequent private random draws. It has no bearing on the primary editing comparison or generalization to other projects.

## Scope

Can a responder which obtains at most four individual agreement bits on each trial, and no other information about that trial’s history, reproduce these particular choices? Give it the previous response vector, prompt template, fixed context, audit distribution and all earlier trials and answers. It can switch strategies between trials, randomize and choose the next index from the bits observed so far. Its random tape is independent of the current draw. The null requires that its **conditional response law** can be generated this way on every trial. An average read allowance, a global feature, a response lookup keyed by the whole prompt or disclosure of any sampling information about the new draw falls outside the null.

Use the verified game solutions from [the repeat analysis](../noise_floor/README.md). Choose the context with the greatest certified minimum disagreement from the original recorded follow or invert vector in each profile. Both use the Go CSV task C35 with start 0. Granite has producer 0, Qwen3 has producer 1. Coder has an exact constant fit within each context. This method has zero guaranteed separation for it, so it receives no new requests.

## Fixed events and error guarantee

| Profile | Eligible histories /60 | Minimum discrepancy per draw | Fresh calls | Threshold |
|---|---:|---:|---:|---:|
| Granite 4.0 Micro | 21 | 1/21 | 76 | 1/40 |
| Qwen3 4B Instruct 2507 | 30 | 2/30 | 54 | 1/40 |

Within a profile take the entire assigned sample with independent uniform replacement from its support. A success is a valid response selecting the same program as the original Raw code decision on that exact message. Count distinct histories and exact text separately, but use every draw in the denominator. Each profile has one claim. Reject its restricted explanation only on all successes in a fully sealed audit. Any mismatch, missing assignment or invalid answer is inconclusive for that profile. No replacement, adaptive exclusion, outcome-dependent stopping, extension or significance tests on subgroups.

Given prior information, the next draw is independent of the chosen tree. Every allowed tree must differ from the reference vector on mass at least t. A mixture obeys the same bound. Even conditional on all previous matches, the next match probability is at most 1−t. Thus the event of m matches has probability at most (1−t)^m. Each m is the first integer making this bound at most 1/40. A union bound across both profiles is at most 1/20 without assuming independence between profiles. This error guarantee concerns fresh draws conditional on the old responses, the frozen support and the stated restrictions. It gives no confidence statement about a population of models or tasks.

## Delivery and record

Take a private stream of operating-system random bytes once before dispatch. Draw the four first profiles uniformly from all balanced orders. Then draw all Granite and all Qwen3 indices in that order. Use rejection sampling, discarding each byte at or above the largest multiple of the number of choices no greater than 256. Index the ascending list of choices by the remainder, starting at zero. Consume exactly one accepted byte per draw without reshuffling or balancing the realized counts. Store every byte used and the mapping for later replay. No live respondent, prompt or decoder receives this material. A local hash and timestamp cannot prove independent entropy or privacy against a compromised experimenter.

Each block takes 19 Granite draws and respectively 14, 13, 13, 14 Qwen3 draws. Use the exact original wire request, manifest, schema, parser and 32-token limit. Start a fresh cloud-disabled loopback service per profile per block. No simultaneous services. Within a block prefix state can persist. Report token counts, delivery timing, raw agreement and all disagreements. The test cannot distinguish a whole-prompt cache from other sources of information.

These two separate rosters add at most 130 local calls and 4,160 generated tokens at no added expense. Estimate 3–7 minutes serially including model loads. Schedule after the transfer controller releases the local worker. Begin before 04:20 UTC on 16 December 2026 and send no new requests at or after 04:30 UTC. A validated prefix may continue only while time remains. An uncertain send is never repeated. If unavailable, report the received count without a rejection claim. Check chronology and both seals before scoring. Never treat replays as additional evidence of good decisions, successful edits or internal counting.
