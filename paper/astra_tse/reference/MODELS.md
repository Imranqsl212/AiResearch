# Which model files do the logs identify?

On 16 December 2026 we fetched the four small public registry manifests. The SHA-256 of each unmodified response body equals the complete manifest digest in every corresponding frozen plan. The public model pages also showed the same 12-character prefixes and the Q4_K_M quantization. Each tag is mutable. The full digest and the included registry response identify the recorded version.

| Model | Public Ollama tag | Manifest | Model layer bytes | Release replies |
| --- | --- | --- | ---: | ---: |
| Qwen3 | [`qwen3:4b-instruct-2507-q4_K_M`](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M) | [`0edcdef34593`](models/release_t.json) | 2,497,280,480 | 1200 |
| Ministral | [`ministral-3:3b`](https://ollama.com/library/ministral-3:3b) | [`f04aa1c738f6`](models/release_m.json) | 2,953,825,504 | 1200 |
| Qwen2.5-Coder | [`qwen2.5-coder:7b`](https://ollama.com/library/qwen2.5-coder:7b) | [`dae161e27b0e`](models/release_c.json) | 4,683,074,048 | 270 |
| Granite | [`granite4:micro`](https://ollama.com/library/granite4:micro) | [`89962fcc7523`](models/release_g.json) | 2,099,502,528 | 0 |

The release column excludes development. A manifest for an unstarted run describes the plan only. The comparison verifies the identity reported in the records. It cannot prove that a runtime loaded particular bytes or that a fresh call would return the same string. No weights are distributed or needed for the comparison.

The public Granite manifest includes a model layer field named `from` with a path under the registry builder's runner account. It is present in the registry bytes themselves. Keeping this field is necessary to verify the original SHA-256. The analysis never follows that path.

Run `python3.11 -B -S -m paper.astra_tse.checks.provenance` from the package root. The check uses the included snapshots. To compare against the live registry, retrieve the indicated manifest as bytes and compare its unmodified SHA-256. Parsing and reserializing the JSON can change the digest. A later difference may reflect a moving tag.

## Qwen3

Retrieved from the [registry](https://registry.ollama.ai/v2/library/qwen3/manifests/4b-instruct-2507-q4_K_M). Applies to `dev_t`, `pickdev_t`, `pickrelease_t`, `release_t`.

- Manifest SHA-256 `0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0`
- Model layer SHA-256 `85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9`
- Template layer SHA-256 `eade0a07cac7712787bbce23d12f9306adb4781d873d1df6e16f7840fa37afec`

## Ministral

Retrieved from the [registry](https://registry.ollama.ai/v2/library/ministral-3/manifests/3b). Applies to `dev_m`, `pickdev_m`, `pickrelease_m`, `release_m`.

- Manifest SHA-256 `f04aa1c738f64e13c625b82ae92504fc0260fa6723b509ed1ece0fa188179b1d`
- Model layer SHA-256 `910e4bf4e2338f181e99796d7452404e85c1b6bbbf8cd0bb094672cf9b6f2f22`
- Template layer SHA-256 `24c6226aca35b16350187fb9125e7cb4e746795c78edd3cb1de45654c7e77181`

## Qwen2.5-Coder

Retrieved from the [registry](https://registry.ollama.ai/v2/library/qwen2.5-coder/manifests/7b). Applies to `dev_c`, `release_c`.

- Manifest SHA-256 `dae161e27b0e90dd1856c8bb3209201fd6736d8eb66298e75ed87571486f4364`
- Model layer SHA-256 `60e05f2100071479f596b964f89f510f057ce397ea22f2833a0cfe029bfc2463`
- Template layer SHA-256 `1e65450c30670713aa47fe23e8b9662bdf4065e81cc8e3cbfaa98924fcc0d320`

## Granite

Retrieved from the [registry](https://registry.ollama.ai/v2/library/granite4/manifests/micro). Applies to `dev_g`, `release_g`.

- Manifest SHA-256 `89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f`
- Model layer SHA-256 `6c02683809a8dc4eb05c78d44bc63bcd707703b078998fa58829c858ab337bb0`
- Template layer SHA-256 `0f6ec9740c765c3fb0dc38fe25f4d283c3bc1ede32b76f81c3a971daef20f76c`
