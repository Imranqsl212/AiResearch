"""Replay the two ca29be66 C5 review packets, each in its own disposable tree."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]
PACKETS = {
    "feedback_evidence.zip": "f61d26c38a370b624d6e77c392ed2ec2d54cbe94e6c393498ab9b32b6c858a56",
    "feedback_evidence_anonymous.zip": "daea3a46eddd1c1eb565e5248a748db1af7c862d01fde5a066aa8d0d07508656",
}
V2 = "analysis/runner_history_panel_20261208_v2"
COMMANDS = (
    "paper.c5.verify_feedback",
    "analysis.quix_contract_reversal_report --check",
    "analysis.quix_archive_replay published",
    "analysis.quix_archive_replay expanded",
    "analysis.quix_rule_omission_report --check",
    "analysis.week2_report --check",
    "analysis.output_provenance_report --check",
    "analysis.feedback_factorial_report --check",
    "analysis.production_patch_report --check",
    "analysis.matplotlib_order_types",
    "analysis.matplotlib_replication_report --check",
    "analysis.matplotlib_axis_integration_20261128.replay --check",
    "analysis.replicate_display_report --check",
    "analysis.swe_recheck --recount",
    "analysis.swe_recheck --recount --allow-cd",
    "experiments.runner_history --check",
    "experiments.runner_history_transfer --check",
    "experiments.runner_history_panel --check",
    "experiments.runner_history_panel_v2 --check",
)
EXTRAS = (
    "experiments.runner_history_transfer --replay",
    f"analysis.runner_history_panel_v2_report --plan {V2}/plan.json "
    f"--responses {V2}/responses.jsonl --report ../comparison.md --figure ../figure.png",
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(folder):
    files = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    files.remove("SHA256SUMS")
    for row in (folder / "SHA256SUMS").read_text().splitlines():
        expected, name = row.split("  ", 1)
        files.remove(name)  # also rejects duplicate or unlisted entries
        if digest(folder / name) != expected:
            raise ValueError(f"Digest mismatch in {name}")
    if files:
        raise ValueError(f"Unbound files: {files}")


def replay(name, expected, extras):
    archive = ROOT / "paper/c5" / name
    if digest(archive) != expected:
        raise ValueError(f"This runner accepts only the frozen packet {name} at {expected}")
    with TemporaryDirectory() as tmp, ZipFile(archive) as packet:
        base = Path(tmp).resolve()
        folder = base / "packet"
        if len(set(packet.namelist())) != len(packet.namelist()):
            raise ValueError("Duplicate path")
        packet.extractall(folder)
        verify(folder)
        print(name, expected, len(packet.namelist()) - 1, "bound files")
        readme = (folder / "README.md").read_text()
        links = re.findall(r"\]\(([^)]+)\)", readme)
        for link in links:
            if not (folder / link).is_file():
                raise ValueError(f"Broken packet link: {link}")
        advertised = {row.split(" (requires")[0] for row in
                      re.findall(r"python3 -B (?:-S )?-m ([^|`\n]+)", readme)}
        advertised = {row.strip().replace(V2 + "/comparison.md", "../comparison.md")
                      .replace(V2 + "/figure.png", "../figure.png") for row in advertised}
        if not advertised or advertised.difference(COMMANDS + EXTRAS):
            raise ValueError(f"Check advertised commands: {advertised}")
        print(len(links), "links and", len(advertised), "distinct advertised commands checked")
        failures = []
        for command in COMMANDS + (EXTRAS if extras else ()):
            args = shlex.split(command)
            flags = ["-I", "-B"] + ([] if command in EXTRAS else ["-S"])
            # -I strips PYTHONPATH and the user site. Add only the newly extracted root.
            code = ("import os,sys,runpy;sys.path.insert(0,os.getcwd());"
                    "sys.argv=sys.argv[1:];runpy.run_module(sys.argv[0],run_name='__main__',alter_sys=True)")
            print("$ python", *flags, "-m", command)
            proc = subprocess.run([sys.executable, *flags, "-c", code, *args], cwd=folder,
                                  env={"PATH": os.defpath, "HOME": str(base), "TMPDIR": str(base)},
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
            print(proc.stdout.decode("utf8", "replace").replace(str(base), "<temp>")
                  .replace(str(Path.home()), "<home>").rstrip())
            print("exit", proc.returncode)
            if proc.returncode:
                failures.append(command)
        verify(folder)
        if failures:
            raise ValueError(f"Failed commands: {failures}")
        if extras:
            if digest(base / "comparison.md") != digest(folder / V2 / "comparison.md"):
                raise ValueError("Regenerated V2 table differs")
            print("Regenerated V2 table matches. Figure byte equality (font and renderer dependent):",
                  digest(base / "figure.png") == digest(folder / V2 / "figure.png"))
        print("Reverified unchanged packet after", len(COMMANDS) + len(EXTRAS) * extras, "commands")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extras", action="store_true", help="replay pandas and redraw with Pillow")
    options = parser.parse_args()
    print(sys.version)
    for filename, sha in PACKETS.items():
        replay(filename, sha, options.extras)
