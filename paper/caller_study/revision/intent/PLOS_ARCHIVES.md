# Replaying the earlier batches from the journal files

The earlier records occupy five of the journal uploads so that no individual file exceeds the submission limit. Each stream is complete in one zip member. No model text has been edited. Keep the gzip files compressed. Do not execute generated model responses.

1. Extract S1, S2, S3, S10, S11 and S12 File into **the same empty directory**. No names overlap. Extract all other supplements separately. S2 contains this guide and the two files for optional reconstruction.
2. In the common directory run the following offline checks with CPython 3.11. The historical REPLAY.md uses the original two-archive numbering. Its extraction step is already complete. The original two manifests still list every file in those two packages.

~~~sh
python3.11 -BS -m paper.caller_study.revision.package --verify
python3.11 -BS -m paper.caller_study.verify
python3.11 -BS -m paper.caller_study.revision.analysis followup-data replay-results
~~~

The last command uses a new output directory. Compare its verified.json and 22 CSV files to S4 File extracted separately. The expected total is 535,505 received answers across the original and follow-up studies. Another 9,415 requests were never launched. These counts predate the new registered comparison in S8.

3. For the optional full stream audit in S8, recreate the original two archive names in a **new** directory. Substitute a path to this directory for the argument to the S8 deep check.

~~~sh
python3.11 -ISB restore_archives.py rebuilt_archives
~~~

The reconstruction checks every input and output member against original SHA-256 digests. The compressed container may differ across versions of zlib. The original gzip streams are copied unchanged. All checks can run without a GPU, model weights or network access.

| File | Contents |
|---|---|
| S2 | Original replay code, manifests, model inventory and the seven and small batches |
| S10 | The cross and large batches of S2 |
| S11 | The other and repeat batches of S2 |
| S3 | S3 manifest, seven, large, matched and twelve batches of the prior and length comparisons, including the interrupted schedule |
| S12 | The remaining diverse, tiny and compact batches |
