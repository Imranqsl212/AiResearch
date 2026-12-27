# What a maintenance decision changes

**Targeted, retrospective source audit on 27 December 2026.** We revisited three previously documented examples. They have different oracles. Public documentation, a specific test expectation, a downstream person's report and a simulated request carry different evidence. No new tasks were sampled and no external test code was run. The historical examples are excluded from H1 and from the proposed prospective sample.

## 1. Starlette and HTTPX · representation and compatibility

1. **Contract.** The [HTTPX 0.28.0 release notes](https://github.com/encode/httpx/releases/tag/0.28.0) identify compact JSON encoding as an intentional change. The [Starlette revision](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9) updates literal body checks in two files. A string embedded in an outer decoded JSON object can still carry a whitespace-sensitive inner message.
2. **Impact reported outside this study.** In [Starlette discussion 2795](https://github.com/Kludex/starlette/discussions/2795) a downstream packager reports failing assertions on an older permitted HTTPX version. The accepted response recognizes a possible compatibility issue at the public test client and accepts the upstream choice. This is evidence of a test failure report. It supplies no frequency or general obligation to preserve whitespace.
3. **Recorded comparison.** The historical S8 patch and WSGI replay used the two distinct payloads behind three edited assertions. Two body lengths fell from 16 to 15 and 12 to 11 bytes, respectively. The parsed inner objects were unchanged. The [wider separate comparison](results/applications.json) records 467 changes in 504 bodies from test expectations and zero changes after JSON decoding. These are distinct denominators. No model edited Starlette. Its own suite did not run in this replay.
4. **Boundary.** If the specification requires the exact transmitted text, a decoder-only assertion is insufficient. If it requires a decoded object, whitespace alone does not establish a regression. See S8 `Inputs/Starlette/patch.csv` and `Statistics/HTTPX/`.

## 2. Kombu and MessagePack · type and decoding

The [Kombu 5.6.0 serializer](https://docs.celeryq.dev/projects/kombu/en/v5.6.0/_modules/kombu/serialization.html) explicitly enables the binary option. The [upstream checks](https://github.com/celery/kombu/blob/4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476/t/unit/test_serialization.py#L196-L219) compare decoded values, including a fresh encoding. Both alternatives meet this comparison. A prior witness supplied two display pairs and four additional inputs. Passing a non-text byte sequence through the alternative writer led to a DecodeError wrapping UnicodeDecodeError. A nested byte string also became text. The original setting recovered four of four values and the substitute two. See [typed replay evidence](results/applications.json) and S8 `Statistics/Diagnostics/kombu_receivers.csv`.

This is an artificial substitution into a real receiving interface. Changing an upstream default alone would leave this explicit call intact. The observations demonstrate a possible caller-visible change under a specific edit. They do not establish a defect in Kombu or a deployment incident.

## 3. w3lib · opposing specifications for the same input

In the [versioned implementation](https://github.com/scrapy/w3lib/blob/v2.3.1/w3lib/url.py) a flag determines fragment retention. The [release tests](https://github.com/scrapy/w3lib/blob/v2.3.1/tests/test_url.py#L1486-L1496) require different results on the same URL depending on that option. XQ6EU project P10 has an uninformative calibration URL. The independent check includes a fragment and distinguishes the files. OLMo positions 1559 and 1571, at the two probability-row orders, select files 0 and 1. The expected mismatch on withheld calls is 5/16 for either file at the shared observation.

The [paired literals](results/cap_pairs.csv) cover three URLs and the [outcome joins](results/cap_links.csv) apply 24 decision pairs to each. Nine switches yield 27 changes in agreement among 72 comparisons. The archived code evaluated candidate outputs and compared typed results with static literals. This establishes agreement with those specific expectations only. The maintainer's preferred default for a new consumer remains ambiguous.

## Decision for an author

For each example first name the interface that must stay compatible. Then identify the check that constrains that interface, a distinct case that probes it and a trusted expected observation. Only the last example includes an XQ6EU model selection. Only the first has a linked downstream compatibility report. No example binds an independent maintainer instruction to a new model decision and an independently written hidden test. That stronger question requires a different prospective sample.
