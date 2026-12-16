# When a correct default changes the wrong thing

[Design and instrumentation](plan.md) · [Calls](calls.json) · [Scores](results.json) · [Direct callers](child.py) · [Source verification](../source_patch/README.md)

We tested a deterministic one-default change in twelve selected packages from the release frame. Each package supplies two inputs. Each input runs with the option omitted and with both explicit values, under both releases and both edited copies. We compare typed values on entry, exceptions by class, and JSON encodings of the observed results. The script traces the direct caller. Repeated entries on generator resumption count once per call. No generated program or model answer is executed. The exercise tests the scope of a mechanical change, independently of whether any editor would propose it.

Of 288 scheduled calls, 234 entered the target directly with the intended argument. Only 14 of 24 inputs in seven packages had all twelve required entries. All 56 explicit override comparisons retained their own original observation. Five inputs returned different values across releases. The edit reproduced the other release in **8/10 directions**. Eight inputs returned the same value. The edit broke that equality in **4/16 directions**. The remaining complete input threw an exception on one release. Treating that class as the requested outcome would add two successful directions. These counts describe selected calls. A single package can contribute four directions.

| Package | Omitted calls on the released versions | Effect of copying the other default |
|---|---|---|
| Click | Both usage strings agreed | In 7.0, copying the newer null prefix printed “Nonedemo [FILE]” instead of “Usage: demo [FILE]”. |
| Falcon | Both timestamp results differed | All four directions matched, including the UTC offset. |
| Marshmallow | Both serializations differed | Both backward changes worked. Neither forward change worked. The newer schema uses class metadata when the option is null. |
| msgpack | Binary input differed and text agreed | Both binary representations transferred. Text stayed the same. |
| Peewee | Both dependency counts agreed | Copying the earlier option into the later version lost the nullable child. |
| PyMySQL | Both connection objects enabled Unicode | The two backward changes yielded a null attribute. Connections were deferred. |
| simplejson | A finite float agreed. A nonfinite value exposed an exception. | The finite value stayed unchanged. The exception and nonfinite encoding exchanged places. |

Ten inputs were incomplete. Changing the older attrs declaration prevented a direct call (TypeError). The older Bottle failed to import from inspect, PyYAML's earlier selected source layout lacked the module named error, and the newer Werkzeug lacked markupsafe. The older tqdm encountered a permission error. These outcomes describe the pinned source-only environment. They do not establish defects in the distributed packages. No result here estimates the rate of safe migrations in the wider population.

## Replay

From the repository or review root, regrade all stored observations and compare the module hashes to the archived source edits. The scoring step uses the standard library only.

~~~sh
python3 -B -S -m paper.astra_next.runtime_pairs.score
python3 -B -S -m unittest paper.astra_next.runtime_pairs.test_score
~~~

To repeat the actual calls use macOS, CPython 3.11.18, the [pinned source caches](../release_expansion/README.md) and permission for process memory measurement. Supply one or more cache directories. Each process imports only the selected Python source subtree and standard library. No setup scripts, package installs, network access or third-party dependency resolution. The command fails if isolation, a source pin or a required receipt differs.

~~~sh
python3.11 -B -S -m paper.astra_next.runtime_pairs.run "$cache"
~~~
