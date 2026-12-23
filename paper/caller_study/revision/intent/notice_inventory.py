"""Compare local registry notices with locked metadata. No network or model loader."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]


def inventory(folder):
    def get(p):
        return json.loads(p.read_bytes())

    original = get(SOURCE / "artifacts.json")
    old = get(SOURCE / "followup/models.json")
    new = get(HERE / "models.json")
    originals = {(i["tag"], i["manifest"], i["layers"]["license"]["digest"]) for i in original}
    followup = {(i["tag"], i["manifest"], i["layers"]["license"]["digest"]) for i in old}
    if not originals <= followup or len(old) != 15 or len(new) != 4:
        raise ValueError("Reconcile the three model inventories first")
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("tag", "runs", "manifest_sha256", "notice_url", "notice_sha256",
                     "notice_bytes", "heading", "output_reuse_review"))
    tags, notices = set(), set()
    for m in [*old, *new]:
        tag = m["tag"]
        registry = m["registry"]
        layer = m["layers"]["license"]
        digest = layer["digest"].removeprefix("sha256:")
        if tag in tags or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError(tag)
        if registry != "https://registry.ollama.ai/v2/library/" + tag.split(":")[0]:
            raise ValueError("Check registry for " + tag)
        path = folder / (digest + ".txt")
        if path.is_symlink() or path.stat().st_size != layer["bytes"] or layer["bytes"] > 12000:
            raise ValueError("Unexpected notice size for " + tag)
        b = path.read_bytes()
        if sha256(b).hexdigest() != digest:
            raise ValueError("Unexpected digest for " + tag)
        header = " ".join(b.decode("utf-8").strip().split())[:110]
        if header.startswith("Apache License Version 2.0, January 2004"):
            name = "Apache License Version 2.0"
        elif "MIT License" in header:
            name = "MIT License"
        else:
            raise ValueError("Inspect the notice for " + tag)
        if m in new:
            source = "client panel"
        elif (tag, m["manifest"], layer["digest"]) in originals:
            source = "original + follow-up"
        else:
            source = "follow-up"
        writer.writerow((tag, source, m["manifest"], registry + "/blobs/" + layer["digest"],
                         digest, len(b), name, "open"))
        tags.add(tag)
        notices.add(digest)
    print(f"Matched {len(tags)} locked entries to {len(notices)} notice files")
    return output.getvalue().encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local files named <sha256>.txt")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = inventory(args.folder)
    out = HERE / "registry_notices.csv"
    if not args.check:
        out.write_bytes(result)
    if out.read_bytes() != result:
        raise SystemExit("Inventory mismatch")
