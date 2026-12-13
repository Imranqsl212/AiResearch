"""Export only prospective design material for independent review."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
FILES = """design/PREREGISTRATION.md design/DECISIONS.md design/power.py
design/power.json design/policy.py design/policy.json lab/corpus.py
lab/trials.py lab/factorial.py lab/factorial.json lab/FACTORS.md
lab/test_factorial.py lab/conflicts.py lab/conflicts.json corpus/registry.csv"""
README = """# Registration draft for independent assessment • 13 December 2026

Start with paper/astra/design/PREREGISTRATION.md. This is an unsigned local draft.
No registry has received it. No responses, model weights or dispatch code are included.
The candidate registry is a screening list. The six executable adapters belong to
development. None is a confirmed external project. The large grid and the
11,520 diagnostic pairs describe prompts with zero observed outcomes.

Before registration, attach independent task and test ratings from two readers,
the split by project lineage, exclusion decisions, versioned project trees and
licenses, external pilot estimates, a frozen configuration and final size, approved
resource limits, validated environment and scoring rules, UTC freeze time,
a hashed assignment manifest and a blank deviations log. Keep evaluator secrets
separate from participant materials. Do not authorize a run by signing this file.

Validate from this extracted directory with Python 3.12 and the standard library.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B -S -m unittest paper.astra.lab.test_factorial
python3 -B -S -m paper.astra.lab.factorial --check
python3 -B -S -m paper.astra.lab.conflicts --check
python3 -B -S -m paper.astra.design.policy --check
python3 -B -S -m paper.astra.design.power --check
```
"""


def export():
    docs = {"paper/astra/" + name: (HERE.parent / name).read_bytes()
            for name in FILES.split()}
    docs["README.md"] = README.encode()
    docs["SHA256SUMS"] = "".join(
        f"{sha256(data).hexdigest()}  {path}\n"
        for path, data in sorted(docs.items())
    ).encode()
    out = HERE / "registration-draft.zip"
    with ZipFile(out, "w") as archive:
        for name, data in sorted(docs.items()):
            archive.writestr(ZipInfo(name, (2026, 12, 13, 0, 0, 0)), data,
                             compress_type=ZIP_DEFLATED)
    print(sha256(out.read_bytes()).hexdigest(), out.name)


if __name__ == "__main__":
    export()
