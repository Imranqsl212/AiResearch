# The boundary between the client and the evaluator

## File contract

Use UTF-8 JSON with one object per line and an LF after every record. Only the configuration is a single JSON document. The verifier rejects duplicate member names and non-finite numeric literals. Keep attempt files private until checked for identities and unintended content. This kit contains no model transport.

[profiles.example.json](profiles.example.json) is an artificial, two-family example. A real plan sets `source` to `observed` and must replace all fields. Families, returned IDs and runner names are non-secret identifiers. Each family supplies the requested immutable model identifier, SHA-256 of its actual weights or pinned content manifest, exact runner version, tokenizer and chat-template digests, and effort level or `disabled`. Record how each hash was measured in the laboratory protocol. Different strings cannot authenticate an actual family or provider.

The assignment file has 5,936 lines, one per planned attempt. Each object has bookkeeping fields and one `request`. Send a fresh chat containing only the user text in `request.prompt` with `request.schema` as the decoding constraint and `request.options` as the generation settings. No previous messages, examples, files, tools, prefix reuse across cases, scores, task IDs or hidden settings enter the message. Disable reasoning if supported and record preflight results for each template. A provider may wrap the message differently. Store its version and hash the wrapper separately.

The canonical encoding uses Python `json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",",":"))` in UTF-8. Prompt and reply digests hash their unmodified UTF-8 string bytes, without an added newline. For example, a JSON string answer carries the two quote characters. Hashes of objects use the canonical encoding. The request digest binds the logical request only. It excludes transport headers and credentials. The profile digest binds the settings document for that profile. Attempt IDs include the protocol version, source, profile, trial and logical request. Distinct profiles receive identical text and menus.

## Record contract

Copy all bookkeeping fields from the assignment except `request`. The following additional fields are mandatory even when null.

| Field | Meaning |
|---|---|
| `started_utc`, `ended_utc` | UTC timestamps with a T separator and Z suffix. Record dispatch and terminal observation or censoring time. |
| `status` | `returned`, `failed` or `unknown`. An unstarted assignment has no record. |
| `returned_model` | Server-reported model identifier, or null when unavailable. Keep a mismatch visible. |
| `input_tokens`, `output_tokens` | Reported integer usage, or null when unavailable. Unknown usage has a separate count. |
| `reply` | For a return, the exact response content as a string, including whitespace and any JSON quotation marks. For other statuses use null. |
| `reply_sha256` | Lowercase SHA-256 of the raw content, or null for a non-return. |
| `error` | Null on a return. Otherwise one of `transport`, `host_limit`, `timeout`, `context`, `refused`, `provider`, `interrupted` or `invalid_envelope`. |

A refusal supplied as ordinary content is a returned but invalid reply. The status `failed` requires a known failure. A timeout after transmission with unclear delivery is `unknown`. Save the reservation to durable storage **before** dispatch. On interruption reconcile outstanding reservations against existing receipts. Seal unresolved attempts once as unknown. Do not automatically redispatch any reserved job. End the run upon a budget, identity, host or delivery problem. Preserve the completed prefix and all missing positions. No automatic resume or repair is included.

The ledger accepts a single terminal record per assignment. It refuses changed identifiers, unexpected keys, redelivery, non-UTF-8 data, lines above 65,536 bytes, replies above 8,192 bytes or partial final lines. Keep a rejected original for investigation. Invalid reply syntax within a valid record remains an assigned failure. The scorer never executes model content.

## Interpretation of the report

* `planned`, `records` and the per-profile status vectors distinguish returns, known failures, uncertain outcomes and absent records. A fully recorded plan may include failures. Elapsed milliseconds for returned and censored records are summed separately from token counts.
* `serial_prefix` requires dispatch in the prescribed order, without overlap. `eligible_for_descriptive_comparison` additionally requires observed status, complete returns, known usage within the token limits, exact agreement on the requested model IDs and four control margins per profile. Failure of any condition leaves all scores visible. Check timestamps, digests and actual runtime settings independently.
* `primary` lists block counts, successes under each representation alone, successes on both, failures on both, the paired difference and a separate equal-package estimate. There are 64 blocks but only three informative packages.
* `by_condition` contains unweighted counts of assigned, usable, optimal, tied and clarification choices. The diagnostic rates and costs use display weights. `calibration` uses the two inputs in the prompt. `evaluation` applies the selected file to four different inputs. Both include the specified fee after Q. Missing and unusable records receive a unit loss in the all-assigned calculation. `evaluation_usable` excludes them and is null at zero coverage. Fractions retain their numerator and denominator, with costs measured in fortieths.
* `by_observation` separates shared and distinct results, each with and without a reversal in strict file preference. The two main arms are compared with the same four file policies, using identical calibration information and test inputs.
* The instrument never infers confidence, latency, cost or completion for missing records. Independently determine monetary cost under the deployment contract. A disabled or unsupported setting needs a new, separately labeled protocol.
