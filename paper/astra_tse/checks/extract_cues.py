"""Extract only historical single-source choices, leaving upstream code in the checkout.

This optional step uses the complete earlier checkout and matches all four
sealed histories. The default verifier only needs the resulting compact extract.
"""
from argparse import ArgumentParser
import gzip
from io import BytesIO
import re
from pathlib import Path

from paper.astra_next import record

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "reference" / "cues.jsonl.gz"
SEALS = {
    "transfer_t": "133488380339513c7a038c34e44da7607a297596066ea5823ecbac3759d7edee",
    "transfer_g": "edc6f7c0109d63f917f271458db23714fec064cd731a29953d32c35b36ecc7b7",
    "js_transfer_t": "6ce995eb026de0271a45fef0e57495bd6fea28feca3182c3767f405325a55582",
    "js_transfer_g": "5f33e2845a7d6de259029f0e7a614c4173dd71180621ab9e1acfa242da2c406d",
}


def extract(wave):
    path = record.RUNS / wave
    record.check(record.digest((path / "seal.json").read_bytes()) == SEALS[wave], "prior seal")
    header, calls = record.finished(path)
    js = wave.startswith("js_")
    record.check(len(calls) == (560 if js else 2160), "complete prior roster")
    count = 0
    for prompt, event in calls:
        meta = prompt["meta"]
        if meta["mode"] != "one":
            continue
        count += 1
        record.check(prompt["schema"] == record.spec(values=("A", "B")), "choice schema")
        record.check(event["finish"] == "stop", "response stop")
        body = prompt["prompt"]
        prefix, marker, condition = body.partition("\nBefore today's run" if js else "\nBefore the run")
        record.check(marker and condition and "\nInstalled " in prefix, "missing extraction boundary")
        installed = re.findall(r"^The installed mode is ([AB])\.", prefix, re.M)
        record.check(installed == [meta["labels"][meta["start"]]], "installed letter")
        prefix += "\n"
        rest = marker[1:] + condition
        record.check(prefix + rest == body and "\nInstalled " not in rest, "projection boundary")
        yield dict(wave=wave, meta=meta, trial_id=event["trial_id"], position=event["position"],
                   manifest=event["manifest"], options=event["options"],
                   prefix_sha256=record.digest(prefix), prefix_bytes=len(prefix.encode()),
                   suffix=rest, prompt_sha256=event["prompt_sha256"],
                   input_tokens=event["input_tokens"], response=event["response"],
                   response_sha256=event["response_sha256"])
    record.check(count == (280 if js else 720), "missing previous choices")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    expanded = record.lines(entry for name in SEALS for entry in extract(name))
    if args.write:
        stream = BytesIO()
        with gzip.GzipFile(fileobj=stream, mode="wb", filename="", mtime=0) as fp:
            fp.write(expanded)
        target = TARGET.with_suffix(".new")
        target.write_bytes(stream.getvalue())
        target.replace(TARGET)
    record.check(gzip.decompress(TARGET.read_bytes()) == expanded, "derivative differs from archive")
    print("Historical choice extract", expanded.count(b"\n"), "rows", record.digest(expanded))


if __name__ == "__main__":
    main()
