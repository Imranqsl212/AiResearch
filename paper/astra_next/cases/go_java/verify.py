"""Compile and run the 32 reference files and 16 controlled mutants in scratch space."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile
import urllib.request

from build_cases import HERE, render
from oracle_checks import check_oracles

GO_DRIVER = '''package main

import (
    "encoding/json"
    "io"
    "os"
)

func main() {
    reader := json.NewDecoder(os.Stdin)
    writer := json.NewEncoder(os.Stdout)
    for {
        var x INPUT_TYPE
        if err := reader.Decode(&x); err == io.EOF {
            return
        } else if err != nil {
            panic(err)
        }
        if err := writer.Encode(Transform(x)); err != nil {
            panic(err)
        }
    }
}
'''

JAVA_DRIVER = '''import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;

public class Driver {
    public static void main(String[] args) throws Exception {
        var wire = new ObjectMapper();
        var reader = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var writer = new PrintWriter(System.out, true, StandardCharsets.UTF_8);
        String line;
        while ((line = reader.readLine()) != null) {
            var input = wire.readValue(line, INPUT_TYPE.class);
            writer.println(wire.writeValueAsString(Adapter.transform(input)));
        }
    }
}
'''

# Single, deliberate errors in mode 0. Each must still give the correct visible answer.
MUTATIONS = {
    "C35": [("w.UseCRLF = true", "w.Comma = ';'\n\tw.UseCRLF = true")],
    "C36": [('import (', 'import (\n\t"strings"'), ("enc.Encode(x)", "enc.Encode(strings.TrimSpace(x))")],
    "C37": [("RawStdEncoding", "RawURLEncoding")],
    "C38": [('import "encoding/base64"', 'import "encoding/base64"\nimport "bytes"'),
            ("EncodeToString(x)", r'EncodeToString(bytes.TrimRight(x, "\x00"))')],
    "C39": [(".get()", ".setIgnoreSurroundingSpaces(true).get()")],
    "C40": [(".get()", ".setTrim(true).get()")],
    "C41": [(".get()", ".setTrim(true).get()")],
    "C42": [(".get()", ".setIgnoreSurroundingSpaces(true).get()")],
    "C43": [("new ObjectMapper()", "new ObjectMapper().enable(com.fasterxml.jackson.core.json.JsonWriteFeature.ESCAPE_NON_ASCII.mappedFeature())")],
    "C44": [("writeValueAsString(x)", "writeValueAsString(java.util.Arrays.stream(x).distinct().toArray())")],
    "C45": [("Date(x)", "Date(x / 1000 * 1000)")],
    "C46": [("GREEN, CYAN", "CYAN, GREEN")],
    "C47": [(".splitToList", ".trimResults().splitToList")],
    "C48": [(".splitToList", ".omitEmptyStrings().splitToList")],
    "C49": [(".splitToList", ".trimResults().splitToList")],
    "C50": [(".splitToList", ".trimResults().splitToList")],
}


def check(value, message):
    if not value:
        raise AssertionError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":"))


def checked_jars(work, fetch=False):
    directory = work / "jars"
    directory.mkdir(parents=True, exist_ok=True)
    pins = json.loads((HERE / "jars.lock.json").read_text(encoding="utf-8"))
    jars = []
    for url, sha in pins.items():
        jar = directory / Path(url).name
        if fetch and not jar.exists():
            check(url.startswith("https://repo.maven.apache.org/maven2/"), "Unexpected Maven URL")
            with urllib.request.urlopen(url, timeout=45) as response:
                data = response.read()
            check(digest(data) == sha, f"Unexpected download digest for {jar.name}")
            jar.write_bytes(data)
        check(digest(jar.read_bytes()) == sha, f"Unexpected classpath digest for {jar.name}")
        jars.append(str(jar.resolve()))
    return jars


def run(command, directory, env, data=""):
    result = subprocess.run(command, input=data, encoding="utf-8", cwd=directory, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    if result.returncode:
        raise RuntimeError(f"{command[0]} exited {result.returncode}\n{result.stderr}")
    return result.stdout


def execute(case, source, work, env, jars):
    ident = case["id"]
    inputs = "".join(canonical(e["input"]) + "\n" for e in case["examples"])
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        folder = Path(tmp)
        if case["language"] == "Go":
            kind = {"C35": "[]string", "C36": "string", "C37": "[]byte", "C38": "[]byte"}[ident]
            (folder / "adapter.go").write_text(source, encoding="utf-8")
            (folder / "driver.go").write_text(GO_DRIVER.replace("INPUT_TYPE", kind), encoding="utf-8")
            command = ["go", "run", "adapter.go", "driver.go"]
        else:
            kind = {"C44": "String[]", "C45": "long"}.get(ident, "String")
            (folder / "Adapter.java").write_text(source, encoding="utf-8")
            (folder / "Driver.java").write_text(JAVA_DRIVER.replace("INPUT_TYPE", kind), encoding="utf-8")
            cp = os.pathsep.join([".", *jars])
            run(["javac", "--release", "21", "-encoding", "UTF-8", "-proc:none",
                 "-classpath", cp, "Adapter.java", "Driver.java"], folder, env)
            command = ["java", "-Dfile.encoding=UTF-8", "-classpath", cp, "Driver"]
        output = run(command, folder, env, inputs)
    lines = output.removesuffix("\n").split("\n")
    check(len(lines) == len(case["examples"]), f"{ident} unexpected result count")
    return [json.loads(line) for line in lines]


def mutant(case):
    source = case["files"][0]
    for old, new in MUTATIONS[case["id"]]:
        check(source.count(old) == 1, f"Mutation does not uniquely match {case['id']}")
        source = source.replace(old, new)
    check(source not in case["files"], f"Mutation duplicates a reference for {case['id']}")
    return source


def mismatches(actual, expected):
    check(len(actual) == len(expected), "Result count differs from oracle")
    return [i for i, (x, y) in enumerate(zip(actual, expected)) if canonical(x) != canonical(y)]


def verify_case(case, work, env, jars):
    ident = case["id"]
    samples = case["examples"]
    check(len(samples) == len({canonical(e["input"]) for e in samples}) == 10, f"{ident} sample count")
    expected = [[e["outputs"][mode] for e in samples] for mode in range(2)]
    separating = mismatches(*expected)
    check(0 in separating and len(separating) >= 6, f"{ident} lacks sufficient separating examples")
    outputs = []
    for mode, file in enumerate(case["files"]):
        actual = execute(case, file, work, env, jars)
        failures = mismatches(actual, expected[mode])
        if failures:
            i = failures[0]
            raise AssertionError(f"{ident} mode {mode} example {i} expected {expected[mode][i]!r}, got {actual[i]!r}")
        check(mismatches(actual, expected[1 - mode]) == separating, f"{ident} swapped oracle")
        check(mismatches([actual[0]] * len(actual), expected[mode]), f"{ident} constant survives")
        outputs.append(actual)
    variant = mutant(case)
    missed = mismatches(execute(case, variant, work, env, jars), expected[0])
    check(missed and 0 not in missed, f"{ident} mutant should fail only additional inputs")
    return {
        "id": ident,
        "inputs": len(samples),
        "reference_matches": len(samples) * 2,
        "separating_additional": len(separating) - 1,
        "invariant_additional": len(samples) - len(separating),
        "mutant_mismatch_indices": missed,
        "reference_outputs_sha256": digest(canonical(outputs).encode()),
        "mutant_source_sha256": digest(variant.encode()),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--work", required=True, type=Path, help="Writable scratch directory")
    cli.add_argument("--fetch", action="store_true", help="Download missing locked jars from Maven Central")
    cli.add_argument("--record", action="store_true", help="Replace receipt after a successful complete run")
    args = cli.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    cases_path = HERE / "cases.json"
    check(render().encode() == cases_path.read_bytes(), "cases.json differs from build_cases.py")
    cases = json.loads(cases_path.read_bytes())
    check([c["id"] for c in cases] == [f"C{i}" for i in range(35, 51)], "Unexpected case IDs")
    oracle_counts = check_oracles(cases)
    jars = checked_jars(work, args.fetch)
    env = dict(os.environ, GOENV="off", GOTOOLCHAIN="local", GOFLAGS="", GOEXPERIMENT="",
               GOPROXY="off", GO111MODULE="off", GOCACHE=str(work / "gocache"),
               GOPATH=str(work / "gopath"), HOME=str(work), TMPDIR=str(work))
    runtime = {"python": platform.python_version(), "go": run(["go", "version"], work, env).strip(),
               "javac": run(["javac", "-version"], work, env).strip(),
               "java": run(["java", "--version"], work, env).splitlines()[0]}
    check(runtime["go"].split()[2] == "go1.27.5", "Select Go 1.27.5 on PATH")
    check(runtime["java"].split()[1].split(".")[0] == runtime["javac"].split()[1].split(".")[0] == "21",
          "Select JDK 21 on PATH")
    results = []
    for case in cases:
        result = verify_case(case, work, env, jars)
        results.append(result)
        print(f"{result['id']} passed, mutant failed examples {result['mutant_mismatch_indices']}", flush=True)
    counts = {k: sum(r[k] for r in results) for k in
              ("inputs", "reference_matches", "separating_additional", "invariant_additional")}
    counts.update(cases=len(results), mutants_detected=len(results),
                  swapped_oracles_rejected=len(results) * 2, constants_rejected=len(results) * 2)
    counts.update(oracle_counts)
    receipt = {
        "runtime": runtime,
        "sha256": {name: digest((HERE / name).read_bytes()) for name in
                   ("cases.json", "build_cases.py", "oracle_checks.py", "verify.py", "jars.lock.json")},
        "counts": counts, "results": results,
    }
    target = HERE / "receipt.json"
    if args.record:
        target.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    else:
        previous = json.loads(target.read_bytes())
        for key in ("sha256", "counts", "results"):
            check(previous[key] == receipt[key], f"Receipt mismatch in {key}")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
