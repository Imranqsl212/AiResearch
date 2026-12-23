# Replaying two public request bodies through HTTPX

This is a separate, retrospective application check. The two JSON literals occur at three edited assertions in [the Starlette revision](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9). The edit and the [reported discrepancy](https://github.com/Kludex/starlette/discussions/2795) were known before this check. S5 File verifies the two revisions and assignment of payloads to assertions against pinned Git blobs. The test here uses no downloaded GitHub source, sample-dependent selection or model calls. It leaves the previous studies and all registered endpoints unchanged.

## Design

The client passes a Python value as the json argument to HTTPX Client.post. We use the actual [0.27.2](https://pypi.org/project/httpx/0.27.2/) and [0.28.0](https://pypi.org/project/httpx/0.28.0/) wheels and an in-process [WSGI transport](https://www.python-httpx.org/advanced/transports/#wsgi-transport). Our small application reads the request bytes and checks the content type and declared length. The first route returns the original body as text. The other route serializes the body string inside a JSON object. The client evaluates the outer object and extracts that string. Both routes expose a text comparison and permit an additional JSON value comparison. This does not execute Starlette or its test suite.

The two historical inputs are {"example":123} and {"a":"123"}. Four constructed controls span the kinds of changes expected from the encoders. They use an empty array, two integers, a single Greek letter and the letter plus an integer. Each release ran once in each order, in four fresh read-only processes. All 24 calls used local transport without sockets or live services. The reverse run checks reproducibility and adds no new cases. The two releases share the same supporting packages, which need not match an historical installation.

During preparation the first HTTPX import could not load a library linked to Python's ssl module in the read-only sandbox. The second stopped when certifi tried to create a temporary bundle during import. Neither reached a test request. The parent then put three verified certifi files under the empty working directory and the child preloaded the Python ssl module before isolation. All wheel imports remained inside the sandbox. See httpx_demo.py, isolated.py and httpx_wheels.json for the code and digests.

## Offline validation

The S8 extras check validates the saved bytes, ordering, observed values, reconstructed encodings, payload digests and matches to S5. Repeating only that comparison requires no HTTPX installation. Execute inside a new S8 extraction, with an empty output location.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo check Statistics/HTTPX Inputs/Starlette/patch.csv new-httpx-check
~~~

A new execution of third-party packages is optional. Source versions and wheel hashes are in httpx_wheels.json. The original driver requires macOS, CPython 3.11.18 and isolated child processes. Provide the nine verified wheels in a separate folder. Run the following commands from the extraction. The program never installs packages or replaces existing receipts.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo run wheels local-requests 0.27.2
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo run wheels local-requests 0.28.0
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo run wheels local-requests 0.27.2 --reverse
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo run wheels local-requests 0.28.0 --reverse
python3.11 -B -S -m paper.caller_study.revision.intent.httpx_demo check local-requests Inputs/Starlette/patch.csv local-summary
~~~

## Result

The two recorded public inputs lost one byte each because of the separator space. The WSGI receiver saw 16 versus 15 bytes for the first payload and 12 versus 11 for the second. Of six distinct values, five changed at the text boundary and none changed when decoded. The results concern these versions, this receiver and these inputs only.
