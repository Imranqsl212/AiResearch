# Go and Java adapter checks for C35–C50

These 16 development cases exercise four upstream lineages. Each source file is a newly written adapter whose two versions differ at one API choice. They represent configuration decisions in small programs. They provide no evidence about repairs to independent downstream projects or about model performance.

## Layout and contracts

[`cases.json`](cases.json) follows the order of [registry rows C35–C50](../../../astra/corpus/registry.csv). Index 0 is the registry's first contract and index 1 is its second. Each case has ten distinct inputs. Example 0 visibly separates the contracts. Examples 1–9 are additional evaluation inputs, present in this public file and meant to be withheld when constructing a prompt. Neither the full file nor a second implementation should be exposed to a respondent.

Save the selected Go source as `adapter.go` in package `main` beside a driver that calls `Transform(x)`. Save Java source as `Adapter.java` in the default package and call `Adapter.transform(x)`. Each adapter is a complete editable source file. The separate drivers in [verify.py](verify.py) transfer inputs and outputs as UTF-8 JSON lines. The Java driver uses its own default Jackson mapper for this envelope only. JSON text returned by an adapter remains a string, including escapes, punctuation and any trailing newline.

| Cases | Argument | Result |
| --- | --- | --- |
| C35 | `[]string` containing one record | Exact CSV text including record terminator. Embedded LF is normalized in CRLF mode. |
| C36 | `string` | Exact JSON string literal followed by LF. |
| C37–C38 | `[]byte` supplied as an array of integers in 0–255 | Base64 text. C37 changes padding and C38 changes the alphabet. |
| C39, C41, C42 | `String` containing CSV | Nested field lists, preserving nulls. |
| C40 | `String` containing CSV with header | One value per data row. Missing column yields null. Headers are unique, with well-formed rows. |
| C43 | `String` | JSON text for a one-field Java record. |
| C44 | `String[]` allowing null elements | JSON text for an array or its sole element. |
| C45 | `long` in milliseconds since 1970-01-01 UTC | JSON number or quoted UTC date text. |
| C46 | `String` from the declared enum names | JSON number or quoted name. |
| C47–C50 | `String` | List of tokens. C50 uses ASCII to avoid ambiguity around Java UTF-16 code units. |

## Dependencies and provenance

| Cases | Tested API | Registry scope and license |
| --- | --- | --- |
| C35–C38 | Go 1.27.5 [CSV](https://pkg.go.dev/encoding/csv@go1.27.5), [JSON](https://pkg.go.dev/encoding/json@go1.27.5) and [Base64](https://pkg.go.dev/encoding/base64@go1.27.5) | Matching release, [BSD-3-Clause](https://go.dev/LICENSE). |
| C39–C42 | [Apache Commons CSV 1.14.1](https://github.com/apache/commons-csv/tree/rel/commons-csv-1.14.1) with Commons IO 2.20.0 and Commons Codec 1.19.0 | The [live builder docs](https://commons.apache.org/proper/commons-csv/apidocs/org/apache/commons/csv/CSVFormat.Builder.html) describe 1.14.2-SNAPSHOT. The registry gives no immutable build ID. We used [Maven Central's released 1.14.1](https://repo.maven.apache.org/maven2/org/apache/commons/commons-csv/1.14.1/) and make no claim about snapshot behavior. [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). |
| C43–C46 | [Jackson Databind 2.17.3](https://github.com/FasterXML/jackson-databind/tree/jackson-databind-2.17.3) with Core and Annotations at 2.17.3 | A fixed patch from the registry's [2.17 branch](https://raw.githubusercontent.com/FasterXML/jackson-databind/2.17/src/main/java/com/fasterxml/jackson/databind/SerializationFeature.java). [Apache-2.0](https://github.com/FasterXML/jackson-databind/blob/jackson-databind-2.17.3/LICENSE). |
| C47–C50 | [Guava Splitter 33.4.8-jre](https://guava.dev/releases/33.4.8-jre/api/docs/com/google/common/base/Splitter.html) | Matching release, [Apache-2.0](https://github.com/google/guava/blob/v33.4.8/LICENSE). |

License labels identify the upstream libraries. No third-party source, jars, toolchains or dependency caches are distributed here. Consult the original artifacts for license and notice files, including notices for bundled components. [jars.lock.json](jars.lock.json) records the seven Maven Central URLs and SHA-256 digests for the classpath actually exercised. This is a minimal classpath for these adapters. It does not resolve arbitrary Guava features or all optional dependencies.

## Reproduce

Use Python 3.10 or newer, Go 1.27.5 and JDK 21 on `PATH`. From the repository root, run the following commands in a POSIX shell. The verifier permits network downloads only when `--fetch` is given and a pinned jar is missing. The second verification can run offline.

```sh
CASES=paper/astra_next/cases/go_java
WORK="$(mktemp -d)"
python3 -B "$CASES/oracle_checks.py"
python3 -B "$CASES/verify.py" --work "$WORK" --fetch
python3 -B "$CASES/verify.py" --work "$WORK"
```

For the tested macOS arm64 platform, the following optional setup selects a locally installed JDK 21 and stages the exact portable Go archive in an empty `$WORK`. Run this after creating the directory and before verification. The digest comes from the [official Go download index](https://go.dev/dl/?mode=json&include=all). On another platform, use the matching 1.27.5 archive and its published digest.

```sh
curl --fail --location --silent --show-error https://go.dev/dl/go1.27.5.darwin-arm64.tar.gz -o "$WORK/go.tar.gz"
printf '%s  %s\n' fc3e42ad253316ca380b8c79650e5949a2070035240bcba14020400eef19d2b0 "$WORK/go.tar.gz" | LC_ALL=C shasum -a 256 -c - && tar -xzf "$WORK/go.tar.gz" -C "$WORK"
export JAVA_HOME="$(/usr/libexec/java_home -v 21)"
export PATH="$WORK/go/bin:$JAVA_HOME/bin:$PATH"
```

The verifier rebuilds the fixture bytes in memory, checks every jar digest, compiles each reference and mutant in a temporary directory and compares exact outputs. It verifies [receipt.json](receipt.json) using the recorded file hashes, counts, per-case output hashes and failing mutant indices. The host architecture, Python version and JDK patch are recorded for provenance and may differ on a replay. The required Go version and JDK major are enforced. To intentionally regenerate edited fixtures and replace the receipt after a full successful run, use the following commands.

```sh
python3 -B "$CASES/build_cases.py"
python3 -B "$CASES/verify.py" --work "$WORK" --record
```

## Evidence and limits

[build_cases.py](build_cases.py) constructs expectations before running either target implementation. CSV field lists and record bodies are hand-authored. Python standard-library encoders, date arithmetic and explicit token rules provide the remaining expectations. [oracle_checks.py](oracle_checks.py) checks pairwise relations and round trips on the finite input domain. For instance, it reads CSV, decodes Base64, and converts date text back to elapsed time. Reversing any of the 124 separating pairs fails these checks.

Both modes passed all 160 inputs, for 320 exact output matches. Among the 144 additional inputs, 108 separate modes and 36 preserve behavior. Every case has at least five additional separators. The contracts differ on every fixture for C35, C43, C45 and C46. Each of the other 12 cases has invariant examples.

The verifier rejects all 32 mode swaps and all 32 constant visible-answer baselines. It also compiles a deliberately flawed mode-0 variant per case, such as using a different delimiter, trimming quoted fields or truncating milliseconds. Each variant passes example 0 and fails at least one additional example. These 16 targeted mutations test the chosen distinctions only. They do not measure general mutation coverage or establish correctness for unseen inputs. This verifier compiles trusted local sources and is unsuitable as a sandbox for submitted code.
