# Offline JavaScript adapter evaluator

This optional macOS tool executes a complete ES module on one JSON input. It supports C07 through C34 from the [JavaScript cases](../cases/js/README.md). Every call creates a fresh process and V8 context. It accepts a named `transform` export and awaits its return value.

The intended workload is ordinary programming submissions on the bounded adapter tasks. The tests establish agreement with the authored files on these examples. They do not establish compatibility with arbitrary Node applications or containment of hostile code. Use a trusted local toolchain and build directory. Do not expose this tool as a public service.

## Local prerequisites

The recorded setup used Apple Silicon, macOS 15.1.1, Python 3.14.7 with its standard library, Apple clang 16.0.0 with the macOS 15.2 SDK, and the Homebrew build of Node 26.10.0 with V8 14.6.202.34-node.35. The build needs `clang++`, `xcrun` and `node` on PATH. The Node installation must include matching `include/node` headers and `lib/libnode.147.dylib` under its prefix. The embedded V8 version is checked at runtime.

Use an existing trusted npm installation made from the unmodified [manifest](../cases/js/package.json) and [lock](../cases/js/package-lock.json). The recorded install used npm 11.19.1. Keep generated files outside the source tree. Preparation and evaluation do not download anything. If only a populated npm cache is available, set `cache` to its absolute path and run these commands at the repository root.

```sh
install_root="$(mktemp -d)"
cp paper/astra_next/cases/js/package.json paper/astra_next/cases/js/package-lock.json "$install_root/"
(cd "$install_root" && npm ci --ignore-scripts --no-audit --no-fund --offline --cache "$cache")
```

With the installation already available, set `install_root` to the directory containing both manifests and `node_modules`. Build once in an empty directory and verify the receipt.

```sh
build="$(mktemp -d)"
python3 -B -m paper.astra_next.js_grading prepare "$install_root" "$build"
python3 -B -m paper.astra_next.js_grading verify "$build" > "$build/replay.json"
cmp paper/astra_next/js_grading/receipt.json "$build/replay.json"
```

The macOS process must be able to apply its own sandbox. An enclosing sandbox can prevent this. The tool raises an infrastructure error in that situation. It has no alternate execution path.

## Running one file

```sh
printf '%s\n' 'export const transform = x => x.toUpperCase()' > "$build/example.mjs"
printf '%s\n' '"hello"' | python3 -B -m paper.astra_next.js_grading run "$build" C07 "$build/example.mjs"
```

The CLI accepts one UTF-8 file and reads a JSON value on standard input. The equivalent Python interface follows.

```python
from paper.astra_next.js_grading import execute, prepare, runner_digest

# Call prepare(install_root, build_dir) once if a fresh build is needed.
result = execute("export const transform = x => x.toUpperCase()", "C07", "hello",
                 build_dir=build_dir)
assert result == {"status": "ok", "output": "HELLO"}
```

Setting `ASTRA_JS_BUILD` in the calling process makes the `build_dir` argument optional. Independent calls can run concurrently. The evaluator never caches calls. If storing results externally, include `runner_digest()`, the case ID, the exact file and the input JSON with object insertion order preserved in the cache key.

Only an `ok` result has an `output`. Compare it to the expected value in the caller, preserving JSON types, array order and all whitespace in strings. Python equality alone treats `False` and `0` as equal. The [verifier](verify.py) uses canonical JSON for these fixtures. Infrastructure failures such as unavailable isolation, monitor errors, invalid builds or malformed worker responses raise exceptions. Keep them out of program scores.

| Status | Meaning |
| --- | --- |
| `syntax` | V8 could not compile the complete module. |
| `interface` | Static linking failed or the named callable export is absent. |
| `exception` | Evaluation or the call threw or rejected. |
| `pending` | The promise remained unsettled after draining microtasks. |
| `type` | The return value could not be represented as supported JSON data. |
| `size` | The source or encoded output exceeded its limit. |
| `timeout`, `memory` | A time or memory limit stopped the worker. |
| `process` | The worker terminated abnormally after initialization. The result includes `exit`. |

## Execution boundary

* [libraries.py](libraries.py) selects a package by case ID alone. Preparation checks the two manifests, installed versions and the [SHA-256 digests](bundles.json) of the exact in-memory module graphs. The evaluator never reads example files or expected values. Only the separate verifier opens `cases.json`.
* [The Python launcher](__init__.py) uses a fresh empty working directory, a separate process session, closed inherited descriptors and an environment containing only `TZ=UTC`. It sends the trusted bridge, the selected library graph, one complete file and one input through a pipe. No code is inserted into a wrapper or preprocessed.
* [The native driver](driver.cc) embeds V8 directly from libnode. It does not initialize Node, register host callbacks for JS, or install a dynamic import loader. It requests JIT-less, single-threaded execution and disables code generation from strings. It applies a deny-default macOS sandbox before reading the request. The deprecated `sandbox_init` API and custom profile must work on the host. Initialization failures are fatal. The worker closes stdin, links the trusted graph and narrows the static resolver to the exact package name before compiling the submitted file.
* There are no host APIs for files, network, processes, environment variables, timers, native add-ons or Node built-ins. [bridge.js](bridge.js) removes WebAssembly, shared memory, Atomics, Temporal and `Intl.DateTimeFormat`. The default clock is fixed at epoch zero and V8's pseudorandom seed is 1. Standard synchronous JS, ES modules, top-level await and promise microtasks are supported.
* Source is capped at 8,192 UTF-8 bytes. JSON output is capped at 16,384 UTF-8 bytes and 64 levels of nesting. The bridge accepts finite numbers, booleans, strings, null, dense arrays and plain objects with enumerable string data properties. It avoids implicit `toJSON` conversions and rejects unsupported nested values. Inputs must be ordinary finite JSON values within the small fixture domain.
* The driver sets a two-second CPU limit, a four-second alarm, zero core dump size, a 32 KiB file size limit and a 32-descriptor limit. V8 is configured for 64 MiB old generation, 16 MiB young generation and a 16 MiB ordinary ArrayBuffer allocator. A parent watchdog polls resident memory every 25 ms with a 256 MiB threshold and enforces a six-second wall deadline. These are separate controls. Sampled RSS can transiently exceed the threshold.

## Package coverage

The ES module entry points below preserve the task operations. Imports of private paths, other packages and Node-specific functionality are unsupported. The full package distributions stay in the local npm installation.

| IDs | Package | In-memory implementation |
| --- | --- | --- |
| C07–C10 | papaparse 5.4.1 | UMD factory with a local module object. No streams, files, workers or download support. |
| C11–C14 | prettier 3.5.3 | Standalone ES module with bundled Babel and ESTree plugins. Includes `format`, `formatWithCursor` and `check`. No config or plugin discovery. |
| C15–C18 | js-yaml 4.1.0 | Distributed ES module. |
| C19–C22 | markdown-it 14.1.0 | Distributed UMD bundle with a local module object. |
| C23–C26 | qs 6.14.0 | Distributed UMD bundle with local CommonJS exports. |
| C27–C30 | yargs-parser 22.0.0 | Browser entry and four internal ES modules. No filesystem config, environment loading or Node path normalization. |
| C31–C34 | semver 7.7.2 | Package entry and local CommonJS files in a private module table. |

The [verification receipt](receipt.json) covers all eight inputs in both modes of all 28 cases. It includes 448 value comparisons. Each case also rejects the other mode and a repeated diagnostic answer on the seven scoring inputs for both targets. Additional controls cover benign wrong answers, independent process state, module syntax, incompatible imports, rejected promises, JSON restrictions and resource limits. There are no model submissions in this validation.
