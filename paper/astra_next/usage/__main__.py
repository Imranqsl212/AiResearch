"""Run from the checkout root with python3 -B -S -m paper.astra_next.usage."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import zlib

from .reader import load
from .render import markdown
from .report import report

HERE = Path(__file__).resolve().parent


def outputs(data):
    stem = {"plans": "plans", "partial": "partial", "complete": "usage"}[data["mode"]]
    encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n"
    return {stem + ".json": encoded.encode(), stem + ".md": markdown(data).encode()}


def publish(files, directory, write):
    for name, content in files.items():
        path = directory / name
        if write:
            with NamedTemporaryFile(dir=directory, delete=False) as temp:
                temp.write(content)
            Path(temp.name).replace(path)
        elif not path.is_file() or path.is_symlink() or path.read_bytes() != content:
            raise ValueError("missing or changed report " + name)


def main():
    parser = argparse.ArgumentParser(description="Verify sealed usage.json and usage.md byte for byte.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plans", action="store_true", help="audit only frozen plans and print Markdown")
    mode.add_argument("--partial", action="store_true", help="print sealed-wave coverage with missing seals marked")
    parser.add_argument("--write", action="store_true", help="save JSON and Markdown for the selected mode")
    args = parser.parse_args()
    selected = "plans" if args.plans else "partial" if args.partial else "complete"
    try:
        data = report(load(HERE.parent, selected), selected)
        if args.write or selected == "complete":
            files = outputs(data)
            publish(files, HERE, args.write)
            print("Wrote" if args.write else "Verified", " and ".join(files))
        else:
            print(markdown(data), end="")
    except (ValueError, OSError, EOFError, zlib.error, RecursionError) as error:
        parser.exit(1, f"Usage audit failed | {error}\n")


if __name__ == "__main__":
    main()
