# Can a check in an existing client distinguish the MessagePack choices?

Local exploratory case study, 22 December 2026, 18:12 UTC. The earlier model and decoder outcomes are already known. We selected a package after finding the options it uses in its documentation. We also read its public unit test before planning the replay. No result here enters the registered analysis or the selection of cases in the repository sample.

## Comparison fixed before this replay

The [Kombu 5.6.0 serialization module](https://docs.celeryq.dev/projects/kombu/en/v5.6.0/_modules/kombu/serialization.html) uses the binary type when writing and requests text decoding when reading. Its [two MessagePack tests](https://github.com/celery/kombu/blob/4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476/t/unit/test_serialization.py#L196-L219) compare a stored message with a Python object, then the decoded output of a fresh encoding with that of the stored message. Use the objects in that file as fixed input and target. Verify the original file SHA-256 (ea756ec62a28cc12813a922cb7e9e6d202f404b184ee6c74d835603e5e8047b4) before reading literals. Do not import the tests, execute repository code or redistribute the fixture.

Use Kombu 5.6.0 and the pure Python implementation of msgpack 1.1.2 in an empty isolated process. Compare the registered encoder to both explicit values of use_bin_type. Apply the real Kombu MessagePack reader to each output and to the stored message. Check the two equalities above. The direct comparison to the stored message has no variable encoder, so only the second equality can discriminate the alternatives. Also record whether the newly encoded bytes are identical. The equality of returned values can differ from the equality of encodings.

Then test the four pre-existing inputs associated with the two archived 7B responses. The same release of the upstream serializer must reproduce all eight archived wire values. Check whether each result agrees with the original Python value, including type. Record a failure class or a typed mismatch without assigning a purpose to the calling application. Include all four inputs and all errors. Repeat the entire check in a clean process with input and candidate order reversed. Treat repetitions as technical verification only.

This tests one pair of equalities from one release using an encoder substitution. We do not change Kombu, rerun its full suite, measure a production failure, or imply that it shipped the counterfactual writer. No broker, network connection or model call is involved in the calculation.

## Measured outcome

The released reader recovered the expected object from the stored test message. Both encoders satisfied the second equality. Fresh messages occupied 156 bytes with the binary type and 158 without it. Neither byte sequence was identical to the stored message. The four inputs associated with the previous model choices distinguished the options in two ways. A non-text payload produced a wrapped decoding exception without the binary type. In a separate mapping, the byte string became text with identical visible characters. The string and integer list survived either choice. The unchanged Kombu encoder reproduced the explicit True choices, including the encoded bytes. Both input orders agreed, as did all eight corresponding wire records from the archive.

The application specifies True explicitly, so changing a default argument upstream would not by itself change that application call. This is a substitution check, not evidence of a defect in the application. In the result table the column same_bytes compares the first row pair with the stored test message and the other rows with Kombu's own writer. The matches column checks equality after reading. For the four archived inputs it requires agreement of types and values recursively.

## Replication

In S8 the offline extras step checks both retained receipts and the exact encoded bytes and read outcomes from the older experiment. It does not import third-party modules. Files named forward.json and reverse.json store digests of values, the two message lengths and reader return status. They do not redistribute the original object or message.

A separate, optional live replay uses macOS, CPython 3.11, the standard library and less than 1 MiB of pinned distribution files. Start in the S8 root. These commands use public sources without installing packages. The data collection stage reads only the fixture literals by inspecting the syntax tree after checking the complete file. The first two commands after directory creation fetch the [release test](https://github.com/celery/kombu/blob/4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476/t/unit/test_serialization.py) and [serializer source archive](https://files.pythonhosted.org/packages/4d/f2/bfb55a6236ed8725a96b0aa3acbd0ec17588e6a2c3b62a93eb513ed8783f/msgpack-1.1.2.tar.gz). The commands below use fresh output directories.

~~~sh
mkdir -p local-check/files local-check/derived
curl -q --fail --proto '=https' --output local-check/files/upstream.txt https://raw.githubusercontent.com/celery/kombu/4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476/t/unit/test_serialization.py
curl -q --fail --proto '=https' --output local-check/files/msgpack-1.1.2.tar.gz https://files.pythonhosted.org/packages/4d/f2/bfb55a6236ed8725a96b0aa3acbd0ec17588e6a2c3b62a93eb513ed8783f/msgpack-1.1.2.tar.gz
python3.11 -BS -m paper.caller_study.revision.intent.pin_sources local-check/files/wheels --wheels paper/caller_study/revision/intent/kombu_wheels.json
python3.11 -BS -m paper.caller_study.revision.intent.kombu_replay run local-check/files local-check/out
python3.11 -BS -m paper.caller_study.revision.intent.kombu_replay run local-check/files local-check/out --reverse
python3.11 -BS -m paper.caller_study.revision.intent.kombu_replay check local-check/out Statistics/Legacy/Witness local-check/derived
cmp local-check/derived/kombu_receivers.csv Statistics/Diagnostics/kombu_receivers.csv
~~~
