# Guide to the new repository results

Collection stopped after the first 373 of 700 selected repositories, before aggregate scoring. All 120 R projects and the first 253 of 420 E projects were attempted. The remaining 167 E and all 160 T projects were never requested. The reported E comparison is descriptive for the observed prefix. The planned full comparison is incomplete. The ordering prioritized search matches, so the prefix is selective. See inputs/cutoff.json for the reason. No model received a new prompt. A positive difference favors the local predictor or supplied probabilities. A dash denotes an undefined quantity. Rates are percentages and changes are percentage points.

## From selection to analysis

| Selection | Selected | Attempted | Scanned | With tests | Test files | Other files | Parse failures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic | 120 | 120 | 120 | 100 | 5176 | 9163 | 186 |
| Assertion | 420 | 253 | 182 | 182 | 79618 | 117972 | 685 |

Inventory records include projects with no eligible tests. Each recorded exclusion keeps its original rank. Projects absent from the score denominators were never replaced.

## A. Can other tests predict exact JSON bytes?

| Sample | Candidates | Occurrences | Distinct | With any | Eligible | Scored | Nonzero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic | 1632 | 73 | 37 | 16 | 9 | 30 | 3 |
| Assertion | 16169 | 663 | 464 | 133 | 61 | 392 | 19 |

| Sample | Legacy | Compact | Local | Best per case | Reduction | Central resamples | Sparse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic | 54.17 | 36.11 | 19.44 | 1.39 | 16.67 | −11.11 to 50.00 | yes |
| Assertion | 54.31 | 44.08 | 17.49 | 6.46 | 26.59 | 15.93 to 37.69 | no |

Distinct expectations are deduplicated within projects. Eligibility requires two normalized payload groups. Nonzero counts projects with net gains or losses. The central 95% of 10,000 project resamples describes sensitivity to composition. Sparse means fewer than 20 eligible projects or fewer than ten with nonzero net change.

| Sample | Gain | Loss | Both correct | Both wrong | Better projects | Worse | Tied |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic | 10 | 1 | 15 | 4 | 2 | 1 | 6 |
| Assertion | 107 | 2 | 229 | 54 | 18 | 1 | 42 |

Each pair compares compact with the locally selected rule. The first four counts concern fixtures. The last three concern projects, each with its own error rate.

### Sensitivity to a single change in the comparison

| Check | Topic | Assertion |
| --- | ---: | ---: |
| Primary weighting | 16.67 | 26.59 |
| Equal fixture weights | 30.00 | 26.79 |
| Tie to legacy | 16.67 | 27.35 |
| Equal owner weights | 16.67 | 28.45 |
| Legacy minus local | 34.72 | 36.81 |
| Best possible improvement vs compact | 34.72 | 37.62 |
| Delete one project | 6.25 to 25.00 | 25.36 to 27.86 |
| Five or more groups | 50.00 (2) | 24.57 (27) |
| Remove repeated test files | 16.67 (9) | 29.66 (53) |
| Hold out files | 20.00 (5) | 15.02 (43) |
| Linked calls only | −12.50 (4) | 13.64 (22) |
| No earlier payloads | 16.67 (9) | 26.59 (61) |
| Other-project choice minus local | 16.67 (9) | 26.59 (61) |

Parentheses give the number of contributing repositories for checks that can change eligibility. Linked calls and exclusion of earlier payloads were added during search. The other-project choice is the constant policy with lower mean error in the other eligible repositories.

### What could missing archives change?

| Sample | Eligible | Unscanned | Lower (pp) | Upper (pp) | Break-even (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Topic | 9 | 0 | 16.67 | 16.67 | — |
| Assertion | 61 | 238 | −74.17 | 85.02 | −6.81 |

This exploratory check treats every unscanned project as potentially eligible, apart from known duplicate commits. The bounds allow each missing project any gain from −100 to 100 points. Break-even is the mean gain among them needed to cancel the observed sum if all qualified. A_attrition.csv covers every intermediate number of additional eligible projects. These hypothetical values are separate from the measured scores and resampling ranges.

## B. Which encoding changes were observable?

| Sample | Cases | Projects | Bytes changed | Spaces only | Escaping only | Both factors | Decoded changes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic rotation | 200 | 30 | 193 | 192 | 0 | 1 | 0 |
| Topic all | 358 | 30 | 350 | 349 | 0 | 1 | 0 |
| Assertion rotation | 200 | 89 | 191 | 182 | 0 | 9 | 0 |
| Assertion all | 8515 | 89 | 8435 | 8226 | 0 | 209 | 0 |

Factors are mutually exclusive classifications of the cases that changed. Rotation is the original round-robin budget of up to 200 examples per sample. The full set includes those examples. These calls have no recorded byte target, so a change cannot establish an application failure.

| Sample | Changed (%) | Equal projects (%) | Distinct payloads | Largest project (%) | Legacy bytes | Compact bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic rotation | 96.50 | 93.44 | 192 | 8.50 | 10178 | 9455 |
| Topic all | 97.77 | 93.41 | 348 | 36.03 | 19276 | 17837 |
| Assertion rotation | 95.50 | 94.01 | 174 | 1.50 | 9557 | 8801 |
| Assertion all | 99.06 | 93.80 | 7527 | 10.66 | 411657 | 382602 |

## C. Where do the two settings give different outputs?

| Sample | Operations | Projects | Inputs | Constructed | Project mean | Pooled | Unique |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic tests | 4 | 32 | 196 | 50.00 | 25.10 | 2.55 | 25.15 |
| Topic other | 1 | 5 | 15 | 50.00 | 0.00 | 0.00 | 0.00 |
| Topic all | 4 | 34 | 211 | 50.00 | 25.09 | 2.37 | 25.14 |
| Assertion tests | 5 | 136 | 5568 | 50.00 | 41.55 | 5.23 | 41.22 |
| Assertion other | 5 | 60 | 434 | 50.00 | 21.55 | 14.06 | 21.94 |
| Assertion all | 6 | 140 | 5978 | 50.00 | 34.77 | 5.89 | 34.45 |

Constructed uses four original inputs for each represented operation. Project mean gives projects equal weight within operations and then operations equal weight. Pooled gives every within-project distinct input equal weight. Unique counts shared typed inputs once per operation. All is the deduplicated union of tests and other files.

### Operations in the assertion sample

| Operation | Projects | Inputs | Sensitive | Constructed (%) | Source (%) | Unique (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| json.dumps | 124 | 5529 | 230 | 50.00 | 4.14 | 3.12 |
| html.escape | 0 | 0 | 0 | 50.00 | — | — |
| base64.b64encode | 57 | 207 | 9 | 50.00 | 4.83 | 5.14 |
| shlex.split | 1 | 1 | 0 | 50.00 | 0.00 | 0.00 |
| urllib.parse.parse_qsl | 0 | 0 | 0 | 50.00 | — | — |
| io.StringIO | 20 | 127 | 0 | 50.00 | 0.00 | 0.00 |
| builtins.sorted | 39 | 107 | 106 | 50.00 | 99.68 | 98.44 |
| unicodedata.normalize | 4 | 7 | 7 | 50.00 | 100.00 | 100.00 |
| itertools.accumulate | 0 | 0 | 0 | 100.00 | — | — |
| statistics.quantiles | 0 | 0 | 0 | 50.00 | — | — |

### Expected loss for the same recorded decisions

The table uses the deduplicated union in E. Prior and supplied are error rates on source inputs. Old gain compares the two displays on the original inputs for these same operations. Source gain changes only the inputs. The last column removes one operation at a time. The control uses both original scores out of 96, each with a threshold of 72.

| Profile | Control | Prior | Supplied | Old gain | Source gain | Deletion range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SmolLM2 360M | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Granite 4.0 350M | fail | 18.22 | 17.39 | 0.42 | 0.83 | 0.00 to 1.00 |
| Qwen2.5-Coder 1.5B | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Qwen2.5 0.5B | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Qwen2.5-Coder 0.5B | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Qwen2.5 1.5B | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Qwen2.5 7B | pass | 20.64 | 6.20 | 14.58 | 14.44 | 7.37 to 17.33 |
| Qwen2.5-Coder 7B | pass | 16.56 | 13.08 | 5.00 | 3.47 | 1.18 to 4.17 |
| Qwen2.5 14B | pass | 17.38 | 17.31 | 2.08 | 0.07 | 0.00 to 0.08 |
| Qwen2.5-Coder 14B | pass | 17.39 | 10.43 | 9.17 | 6.95 | 4.35 to 8.35 |
| Granite 3.3 2B | pass | 16.52 | 12.21 | 6.67 | 4.30 | 0.18 to 5.16 |
| Granite 3.3 8B | pass | 16.55 | 12.21 | 6.25 | 4.34 | 1.22 to 5.21 |
| Mistral 7B | pass | 17.43 | 3.48 | 21.25 | 13.96 | 8.75 to 16.75 |
| Mistral NeMo 12B | fail | 17.39 | 17.39 | 0.00 | 0.00 | 0.00 to 0.00 |
| Phi-4 14B | pass | 17.39 | 10.47 | 8.75 | 6.92 | 4.30 to 8.30 |

## D. Predicting written ensure_ascii choices across files

| Sample | Projects | Files | Calls | True | False | Other projects | Local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic explicit | 9 | 45 | 128 | 100.00 | 0.00 | 0.00 | 0.00 |
| Topic with omissions | 50 | 534 | 1566 | 9.77 | 90.23 | 9.77 | 7.42 |
| Assertion explicit | 90 | 2943 | 5487 | 93.10 | 6.90 | 6.90 | 5.71 |
| Assertion with omissions | 164 | 14630 | 39920 | 12.25 | 87.75 | 12.25 | 10.42 |

The last four columns are mean project error rates in percent. The two constants always predict the indicated Boolean. The other-project predictor uses all calls from the remaining eligible projects. The local rule learns from other files only. Ties predict True. Including omissions uses the documented default for calls without this option.

## Trace the primary comparison

Each link points to the first recorded source location of the first distinct expectation by hash in an eligible E project. It illustrates the audit trail. The project statistics use every eligible expectation, including those elsewhere in the repository. See sites.csv and A_fixtures.csv for the complete locations and training counts.

| Repository | Cases | Groups | Compact errors | Local errors | Gain | Loss | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [1kbgz/baseroute](https://github.com/1kbgz/baseroute/blob/dd8851122e854bf1da3dfa0b97f74bf718227771/baseroute/tests/test_types.py#L207) | 14 | 14 | 0 | 0 | 0 | 0 | 0.00 |
| [996er/protolens](https://github.com/996er/protolens/blob/c681c8397ca6aa70f4af61006d7e18ff744144cb/tests/test_core.py#L1692) | 2 | 2 | 1 | 2 | 0 | 1 | −50.00 |
| [ALikesToCode/MultiLLM-Proxy](https://github.com/ALikesToCode/MultiLLM-Proxy/blob/ab37fe9d1809fff2535bbb076eae704e02e0b272/tests/test_usage_reservations.py#L214) | 5 | 5 | 1 | 1 | 0 | 0 | 0.00 |
| [AliRn76/panther](https://github.com/AliRn76/panther/blob/7157e7cab4256446c561e2c05496241751b207fe/tests/test_response.py#L446) | 11 | 11 | 0 | 0 | 0 | 0 | 0.00 |
| [Asterrus/nearest_trucks](https://github.com/Asterrus/nearest_trucks/blob/169e438675d23794784c0fef1266f12463adbd82/tests/url/test_truck%20url.py#L39) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [CMU-313/fall-22-hw4-team-otters](https://github.com/CMU-313/fall-22-hw4-team-otters/blob/0b8decff780b7e570a0ad7e7a46bb102e44093b8/app/tests/test_routes.py#L80) | 2 | 2 | 2 | 2 | 0 | 0 | 0.00 |
| [CivicOSInstitute/project-ortus](https://github.com/CivicOSInstitute/project-ortus/blob/874fbfb95105c2c1e361476135311618e3a18ff4/tests/test_http_transport.py#L389) | 2 | 2 | 1 | 1 | 0 | 0 | 0.00 |
| [FranciscoTxz/GymSystem](https://github.com/FranciscoTxz/GymSystem/blob/7b062d36a54981bf0d64a9feb6d926a4e391abdc/tests/unit/test_common/test_exceptions_handler.py#L56) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [HungNguyen501/python-fastapi](https://github.com/HungNguyen501/python-fastapi/blob/ec72199104d411212e30c892a75872ac0f4bda22/src/api/v1/tests/test_user.py#L34) | 4 | 4 | 0 | 0 | 0 | 0 | 0.00 |
| [Icosa2050/brandname-generator](https://github.com/Icosa2050/brandname-generator/blob/9145e018aa02efa0d959d2b4e1a2c9a544bc51dc/tests/brandpipe/test_http_client.py#L199) | 2 | 2 | 0 | 0 | 0 | 0 | 0.00 |
| [LLM-4-People/ModelWatcher](https://github.com/LLM-4-People/ModelWatcher/blob/9406527d34a34b030d656e349dd24dba4c4489c0/scripts/tests/test_security_boundaries.py#L1953) | 9 | 9 | 0 | 0 | 0 | 0 | 0.00 |
| [LX-CodeReview/sentry__sentry__codehawk__PR67876__20260407](https://github.com/LX-CodeReview/sentry__sentry__codehawk__PR67876__20260407/blob/44474b7541d605de47dad7e7a8caf899c02b1023/tests/sentry/integrations/github/test_client.py#L310) | 12 | 12 | 3 | 3 | 0 | 0 | 0.00 |
| [Lokesh-Tallapaneni/veloce](https://github.com/Lokesh-Tallapaneni/veloce/blob/d2d357c501f744c74fd1bc6fa28fad4e227257b5/tests/test_http_e2e.py#L105) | 29 | 26 | 2 | 2 | 0 | 0 | 0.00 |
| [MKD2004/CADIS](https://github.com/MKD2004/CADIS/blob/3063bcc312d5e5ea2da978319f269ef480990922/backend/tests/unit/test_llm.py#L76) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [OmniNode-ai/omnibase_core](https://github.com/OmniNode-ai/omnibase_core/blob/8094e57862ba262d9be4e438a3a28df507baeabe/tests/unit/contracts/test_http_contracts.py#L180) | 8 | 8 | 8 | 0 | 8 | 0 | 100.00 |
| [Ping-Varun001/ARGUS-AI](https://github.com/Ping-Varun001/ARGUS-AI/blob/922218a88509b232473d4db17d8878621a122367/tests/unit/test_llm_provider.py#L78) | 3 | 3 | 3 | 0 | 3 | 0 | 100.00 |
| [RNHTTR/airepl](https://github.com/RNHTTR/airepl/blob/a4de0c8b858893bbe9d3bf31bb37ad286793fd24/_airflow/tests/providers/http/hooks/test_http.py#L60) | 2 | 2 | 2 | 2 | 0 | 0 | 0.00 |
| [Roy101/CiteProof](https://github.com/Roy101/CiteProof/blob/eeb5825ebdfd7901a2c0e4866ad60dbfeb39c482/tests/unit/providers_semanticscholar/test_semanticscholar.py#L693) | 5 | 5 | 0 | 0 | 0 | 0 | 0.00 |
| [Soju06/codex-lb](https://github.com/Soju06/codex-lb/blob/60605311f9b41d224a7293c984485fdea3f4e2dd/tests/unit/test_codex_client.py#L233) | 5 | 5 | 1 | 1 | 0 | 0 | 0.00 |
| [Sowbarnika06/razorpay-finsight-ai](https://github.com/Sowbarnika06/razorpay-finsight-ai/blob/6e29fb2783b3f73d2fe1216343a60d7161623407/backend/tests/test_cloud_preparation.py#L144) | 2 | 2 | 0 | 0 | 0 | 0 | 0.00 |
| [TsinghuaCloud/TsinghuaCloud2.0-gui](https://github.com/TsinghuaCloud/TsinghuaCloud2.0-gui/blob/4c91ccc048b846037ab281f8f62221f45e8edf43/version_K_cloud_modify/1/openstack_dashboard/test/api_tests/nova_rest_tests.py#L251) | 23 | 23 | 23 | 0 | 23 | 0 | 100.00 |
| [XAITK/xaitk-saliency-web-api](https://github.com/XAITK/xaitk-saliency-web-api/blob/5573eb7b5ac402849d41835b38e4fd665235a1c4/app/test_main.py#L34) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [agncrow/honeyguide](https://github.com/agncrow/honeyguide/blob/70b0a05c15179b2c4764bb236de4b66a61c0d51e/packages/honeyguide-routing/tests/test_anthropic.py#L297) | 6 | 6 | 6 | 0 | 6 | 0 | 100.00 |
| [akulkarni7a/12](https://github.com/akulkarni7a/12/blob/11084f78ff5d057c0fc38e867a4038db1dfb35e8/tests/sentry/integrations/github/test_client.py#L315) | 13 | 13 | 3 | 3 | 0 | 0 | 0.00 |
| [akulkarni7a/49](https://github.com/akulkarni7a/49/blob/c4a3678e45f41af97e45eafc8b37214c4a4e634a/tests/sentry/integrations/github/test_client.py#L315) | 13 | 13 | 3 | 3 | 0 | 0 | 0.00 |
| [akulkarni7a/50](https://github.com/akulkarni7a/50/blob/f8a802ab968fa33078145154a42edb91addcf418/tests/sentry/integrations/github/test_client.py#L315) | 13 | 13 | 3 | 3 | 0 | 0 | 0.00 |
| [alahmadics/LiteServe](https://github.com/alahmadics/LiteServe/blob/470dc7bccb8c572695c635f9c4a15f8bf232d73b/tests/unit/test_lit_server.py#L508) | 2 | 2 | 0 | 0 | 0 | 0 | 0.00 |
| [arseem/docextract](https://github.com/arseem/docextract/blob/c28bdea8d65ba706a938f095197a72ae25e096ad/tests/test_llm_backends.py#L34) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [automapa/automapa-map-services-python](https://github.com/automapa/automapa-map-services-python/blob/0368bb1f7b0fcab3c9012b4ce66508428f1873d2/tests/unit/test_http_response.py#L14) | 8 | 8 | 0 | 0 | 0 | 0 | 0.00 |
| [beyonders-studio/initiative](https://github.com/beyonders-studio/initiative/blob/3ae3f06196444534b7eef9ed69e974acc9d4784d/backend/app/api/v1/tenant_endpoints/ai_audit_test.py#L214) | 5 | 5 | 3 | 3 | 0 | 0 | 0.00 |
| [bopopescu/Cloud-User-Management](https://github.com/bopopescu/Cloud-User-Management/blob/390988bf4915a276c7bf8d96b62c3051c17d9e6e/kolla-docker/nova/nova/tests/unit/api/openstack/test_wsgi.py#L608) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [brawman2/sentry](https://github.com/brawman2/sentry/blob/b88a8e97f5d377e41853e7e1f9a990ef8e20af3d/tests/sentry/api/endpoints/test_group_notes.py#L159) | 9 | 9 | 8 | 1 | 8 | 1 | 77.78 |
| [chord-observatory/choco](https://github.com/chord-observatory/choco/blob/af5651b25d5580d98ce447b2677fb3c9a02bbe23/tests/test_fengine.py#L102) | 3 | 3 | 2 | 0 | 2 | 0 | 66.67 |
| [code-review-benchmark/sentry__sentry__claude-code__PR67876__20260310](https://github.com/code-review-benchmark/sentry__sentry__claude-code__PR67876__20260310/blob/5a35881c77c49c39c80530dfc61c9156ef538a64/tests/sentry/integrations/github/test_client.py#L310) | 12 | 12 | 3 | 3 | 0 | 0 | 0.00 |
| [code-review-benchmark/sentry__sentry__qodo-extended-summary__PR67876__20260313](https://github.com/code-review-benchmark/sentry__sentry__qodo-extended-summary__PR67876__20260313/blob/b1ad83d66b35de321c4b3795475685a4faa7b69d/tests/sentry/integrations/github/test_client.py#L310) | 12 | 12 | 3 | 3 | 0 | 0 | 0.00 |
| [code-review-benchmark/sentry__sentry__qodo-v2-2__PR67876__20260312](https://github.com/code-review-benchmark/sentry__sentry__qodo-v2-2__PR67876__20260312/blob/344aa102e7818606e29426ebe69d5a680d8727c6/tests/sentry/integrations/github/test_client.py#L310) | 12 | 12 | 3 | 3 | 0 | 0 | 0.00 |
| [cognitivegears/depgate](https://github.com/cognitivegears/depgate/blob/400e52874aa3359cbe05e3142d1560ad7500e5f8/tests/test_proxy_server.py#L769) | 2 | 2 | 0 | 0 | 0 | 0 | 0.00 |
| [daolicloud/daolinet-openstack](https://github.com/daolicloud/daolinet-openstack/blob/3205ae96af7ef510f3e9c31345f958110e1cb072/openstack/openstack-dashboard/openstack_dashboard/test/api_tests/nova_rest_tests.py#L251) | 27 | 27 | 27 | 0 | 27 | 0 | 100.00 |
| [dev-lashwith/feeliq-mcp-server](https://github.com/dev-lashwith/feeliq-mcp-server/blob/40cb31b03cce4b27cbebee52c7685fae2a876dc6/mcp-server/tests/ai/test_cloud_providers.py#L484) | 5 | 5 | 5 | 0 | 5 | 0 | 100.00 |
| [fabioesposito/superseded](https://github.com/fabioesposito/superseded/blob/4f0789599c08c11fdfba661639507172b8b11397/tests/test_providers.py#L259) | 2 | 2 | 1 | 1 | 0 | 0 | 0.00 |
| [fopina/fifa-panini-pack-finder](https://github.com/fopina/fifa-panini-pack-finder/blob/6f319c54dc4af2a93578bcbedd283fbd4ecebd73/tests/test_claim.py#L278) | 4 | 4 | 0 | 0 | 0 | 0 | 0.00 |
| [fremontcw/receipt-sentinel](https://github.com/fremontcw/receipt-sentinel/blob/e75b57e2a0bc597223626aaf0c7dec5112c6e085/tests/categorize/test_llm_client.py#L15) | 3 | 3 | 1 | 1 | 0 | 0 | 0.00 |
| [jschatz1/sentry__sentry__kai__PR67876__20260924](https://github.com/jschatz1/sentry__sentry__kai__PR67876__20260924/blob/de9abb222f4e45b6cc1b4f88b0df5e13bec411ad/tests/sentry/integrations/github/test_client.py#L310) | 12 | 12 | 3 | 3 | 0 | 0 | 0.00 |
| [juntossomosmais/django-stomp-debug-callback](https://github.com/juntossomosmais/django-stomp-debug-callback/blob/c918a338d32e4b3f57be3357bd301d5db78d4fcb/tests/integration/test_views.py#L61) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [linboqiang0613/mini-router](https://github.com/linboqiang0613/mini-router/blob/3851480fa4786b0841c3965f39d763cddbb2e1a5/tests/unit/test_apikey_fallback.py#L573) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [maltemindedal/snaffle](https://github.com/maltemindedal/snaffle/blob/369a0a373881326888173add6e5921d16182bd39/tests/test_http_client.py#L1060) | 2 | 2 | 1 | 1 | 0 | 0 | 0.00 |
| [meridianmcp/Meridian](https://github.com/meridianmcp/Meridian/blob/1a1e995a47ad571cbb30aaa07366055d74e3f0d2/tests/test_tunnel_bridge.py#L1310) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [morepath/morepath](https://github.com/morepath/morepath/blob/7a3904d7232820d5cc86ecd92577d460056b0ce1/morepath/tests/test_path_directive.py#L987) | 5 | 5 | 1 | 1 | 0 | 0 | 0.00 |
| [mylxsw/llm-gateway](https://github.com/mylxsw/llm-gateway/blob/afa0e69c1484fe6d4c69483dd761e0cc50341353/backend/tests/unit/test_services/test_proxy_service_response_passthrough.py#L74) | 3 | 3 | 1 | 1 | 0 | 0 | 0.00 |
| [nimeob/geo-ranking-ch](https://github.com/nimeob/geo-ranking-ch/blob/f0cfb710091c3ab45776a2c05cd8e59a046f52f0/tests/test_bff_token_delegation.py#L306) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [o-ran-sc/aiml-fw-athp-tps-kubeflow-adapter](https://github.com/o-ran-sc/aiml-fw-athp-tps-kubeflow-adapter/blob/23ec645df75f5d0747ff0bf3af0eaee9f93c1a29/test/test_kfadapter_main.py#L233) | 3 | 3 | 3 | 3 | 0 | 0 | 0.00 |
| [onepercentclub/bluebottle](https://github.com/onepercentclub/bluebottle/blob/3f86cbe9e81ffe0f95bd59f01641f27265f2d2be/bluebottle/funding_vitepay/tests/test_webhooks.py#L46) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
| [open-net-worth-ai/open-net-worth](https://github.com/open-net-worth-ai/open-net-worth/blob/31f2e44ac44bd47b5f9f42bcfb69aeadfed36706/tests/test_batch_seam.py#L1004) | 2 | 2 | 1 | 1 | 0 | 0 | 0.00 |
| [phlohouse/phlo](https://github.com/phlohouse/phlo/blob/4a3c5a0fe895e10c2702e683c37369233689259b/packages/phlo-dagster/tests/test_webserver_security_wiring.py#L172) | 2 | 2 | 0 | 0 | 0 | 0 | 0.00 |
| [project-openan/a2a-t-sdk-python](https://github.com/project-openan/a2a-t-sdk-python/blob/376649bce0e057a12db4a1f3023d4844047586d7/tests/corpus/test_llm_stub.py#L76) | 3 | 3 | 0 | 0 | 0 | 0 | 0.00 |
| [python-benchmark/sentry](https://github.com/python-benchmark/sentry/blob/f0fc583e34368e4372c81d9a03310b88e8e349c6/tests/sentry/integrations/jira/test_integration.py#L592) | 4 | 4 | 3 | 0 | 3 | 0 | 75.00 |
| [ramprasadre56/multiagentframework](https://github.com/ramprasadre56/multiagentframework/blob/4352de0fdd1a5a5062c20d4e45887739eb3a1493/python/packages/core/tests/core/test_types.py#L1031) | 7 | 6 | 7 | 1 | 6 | 0 | 85.71 |
| [sg-evals/sentry--23.11.0](https://github.com/sg-evals/sentry--23.11.0/blob/8912ade8a47fc6ae0d6c67dfef420fbf21322c48/tests/sentry/integrations/github/test_client.py#L432) | 13 | 13 | 4 | 4 | 0 | 0 | 0.00 |
| [shujuuu/sentry-claude](https://github.com/shujuuu/sentry-claude/blob/6ae578747fbe94eb74843f31b429e153780cee13/tests/sentry/integrations/github/test_client.py#L315) | 13 | 13 | 3 | 3 | 0 | 0 | 0.00 |
| [snorkel-marlin-repos/mlflow_mlflow_pr_15964_2fb3e41c-0960-4b1c-979a-6be31438752b](https://github.com/snorkel-marlin-repos/mlflow_mlflow_pr_15964_2fb3e41c-0960-4b1c-979a-6be31438752b/blob/747e21821b42bcda65bd717772cb2d91490cf5bf/tests/litellm/test_litellm_autolog.py#L44) | 3 | 3 | 2 | 0 | 2 | 0 | 66.67 |
| [taverntesting/tavern](https://github.com/taverntesting/tavern/blob/290146f2a642a3f0741cbb202466428ff741d9d5/tests/unit/plugins/graphql/test_graphql_request.py#L208) | 2 | 2 | 2 | 0 | 2 | 0 | 100.00 |
