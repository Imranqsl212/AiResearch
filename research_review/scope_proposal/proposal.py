"""Rehearse a scope correction to *unfiled* A-KG entirely offline.

Read-only by default beyond an automatically removed temporary directory.
Optional export is a separate, unsigned author copy. No OSF communication.
"""
import argparse
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "kg"))
import build_kg as kg
old, c = kg.old, kg.c
once = kg.once
KIT = "OSF-A-KG-Scope-PROPOSAL"
PARENT = "b8fa029db6e26819dd671698266e9c95cf61509b5c126f34bcf9cba6455d1ab8"
SLOTS = kg.SLOTS | {"344-42": "KGS_V201_Design.zip", "344-64": "KGS_V204_Measurement.zip"}
CHANGES = {"344-42", "344-64", "344-86"}


def update(files, key, before, after):
    files[key] = once(files[key].decode(), before, after).encode()


def public():
    groups, design_hash = kg.materials()
    design, measures = groups["344-42"], groups["344-64"]
    for key in ("344-42", "344-64"):
        update(design, c.BASE + "check_public.py", kg.SLOTS[key], SLOTS[key])
    update(design, c.BASE + "LOCKS.md",
           "python3.11 -ISB research_review/v2/test_public.py -q",
           "python3.11 -ISB research_review/v2/test_public.py -q\n"
           "python3.11 -ISB research_review/v2/test_bindings.py -q")
    # Insert only the standalone tested function in the reference selector.
    source = c.BASE + "oracles.py"
    text = measures[source].decode()
    c.require(c.digest(measures[source]) ==
              "2beab04ce1ce2c4d3e9d705f228743d7661345d72e7a7b5bca5ec3c1b6940926",
              "base selector drift")
    fix = (HERE / "bindings.py").read_text()
    marker = "def _bindings("
    update(measures, source, text[text.index(marker):text.index("def _imports(")],
           fix[fix.index(marker):].rstrip() + "\n\n\n")
    heading = "## Choose once before checking clues"
    update(measures, c.BASE + "ORACLES.md", heading,
           (HERE / "semantics.md").read_text().strip() + "\n\n" + heading)
    measures[c.BASE + "test_bindings.py"] = (HERE / "test_bindings.py").read_bytes()
    entries = {k: c.digest(v) for group in groups.values() for k, v in group.items()}
    c.require(len(entries) == sum(map(len, groups.values())) == 53, "scope coverage")
    index = c.canonical(entries)
    design[c.INDEX] = index
    uploads = {SLOTS[k]: old.archive(group) for k, group in groups.items()}
    return uploads, index, design[c.BASE + "check_public.py"], design_hash


def answers():
    answer = c.read(kg.responses())
    block = answer["registration_responses"]
    block["344-86"] = once(block["344-86"], "INDEX.json in KG_V201", "INDEX.json in KGS_V201")
    block["344-86"] += (
        "\n\nBefore filing or case access, synthetic checks identified missed name bindings "
        "and false conflicts in the earlier unfiled selector. This revision uses Python "
        "scope and explicit binding sites as specified in ORACLES.md. Eligibility can "
        "change in either direction. No task yield or effect was inspected. The original "
        "frame, dates, selection order, outcomes, analysis, limits and stop rules remain.")
    return old.pretty(answer)


def instructions(items):
    original = items["REGISTRATION_CHECKLIST.md"].decode()
    old_table = original[original.index("| 344-14"):original.index("| 344-86")]
    update(items, "REGISTRATION_CHECKLIST.md", old_table,
           "| 344-42, Study design | Заменить KG_V201_Design.zip на KGS_V201_Design.zip. |\n"
           "| 344-64, Measured variables | Заменить V204_Measurement.zip на KGS_V204_Measurement.zip. |\n"
           "| 344-49, 60, 68, 73 | Четыре прочих архива и их контрольные суммы не меняются. |\n")
    update(items, "REGISTRATION_CHECKLIST.md",
           "# Переход с черновика от 27 декабря на A-KG",
           "# Предложение автору · уточнение привязки имён в A-KG\n\n"
           "Применимо только к неподанному черновику A-KG с локальным индексом "
           "e11c9355297eb0fa20d5dcc8fb79ca86c0dabc01cab53a661bb496491b550585. "
           "Проверить совпадение исходной версии до переноса. Изменяются ровно три поля. "
           "Предыдущие подтверждения не переносить.")
    update(items, "REGISTRATION_CHECKLIST.md", "в отдельном черновике", "в единственном черновике KG")
    update(items, "AUTHOR_DECISIONS.md", "Одобрить точный порядок",
           "Проверить предложенную поправку о привязке имён в ORACLES.md, её влияние на отбор "
           "в обе стороны и подтвердить выбор именно этой редакции. Одобрить точный порядок")
    update(items, "README_RU.md", "**Только предложение автору.**",
           "**Ожидает отдельного решения автора.** Изменена обработка привязок имён. "
           "Сверить два архива и поле 344-86 по памятке. Ничего не переносить без согласия.")
    update(items, "README_RU.md", "Нужен CPython 3.11.18.",
           "Запустить также `python3.11 -ISB research_review/v2/test_bindings.py -q`. "
           "Нужен CPython 3.11.18.")
    update(items, "README_RU.md", "Если автор не согласен именно с KG, сохранить прежнюю версию "
           "без подачи до выполнения её условий.",
           "Если поправка не принята, сохранить прежний черновик без подачи до устранения неоднозначности.")
    update(items, "approval.py", "source['filing_variant']=='A-KG'",
           "source['filing_variant']=='A-KG' and source['scope_proposal']=='KGS'")


def packet():
    base = kg.packet()
    c.require(kg.release(base)["author_archive_sha256"] == PARENT, "different KG source")
    uploads, index, checker, design_hash = public()
    pin = c.digest(index)
    doc, form = old.form(pin, uploads, answers=answers(), slots=SLOTS, edition="KG-SCOPE PROPOSAL")
    before = c.read(base["field_map.json"])["registration_responses"]
    after = doc["registration_responses"]
    c.require(before.keys() == after.keys() and len(after) == 29 and
              {k for k in after if before[k] != after[k]} == CHANGES, "unexpected form changes")
    for field, name in SLOTS.items():
        if field not in CHANGES:
            c.require(uploads[name] == base["UPLOAD_ONLY/" + name], "unexpected upload change")
    items = {k:v for k,v in base.items() if not k.startswith("UPLOAD_ONLY/") and k != "SHA256SUMS"}
    items.update({"UPLOAD_ONLY/" + name:data for name,data in uploads.items()})
    items.update({"INDEX.json":index, "OSF_A_V2.txt":form, "check_public.py":checker,
                  "field_map.json":old.pretty(doc)})
    manifest = c.read(base["manifest.json"])
    c.require(manifest["design_sha256"] == design_hash, "different frame")
    manifest.update(index_sha256=pin, form_sha256=c.digest(form), files=len(c.read(index)),
                    scope_proposal="KGS", parent_archive_sha256=PARENT,
                    uploads={k:dict(file=n,sha256=c.digest(uploads[n])) for k,n in SLOTS.items()})
    items["manifest.json"] = old.pretty(manifest)
    blank = c.read(base["approval-blank.json"])
    c.require(len(blank["evidence"]) == 11 and set(blank["evidence"].values()) == {None},
              "approval form must be blank")
    blank.update(index_sha256=pin, transcription_sha256=c.digest(form))
    items["approval-blank.json"] = old.pretty(blank)
    schema = c.read((old.R / "schema.json").read_bytes())
    html = old.filing_guide.render(doc, schema).decode()
    items["START.html"] = once(html,"</header>",
        '</header><aside><strong>Предложение по привязке имён. В OSF не перенесено.</strong> '
        'После отдельного решения автора проверить поля 42, 64 и 86 по '
        '<a href="REGISTRATION_CHECKLIST.md">памятке</a>. Подача и сбор закрыты.</aside>').encode()
    instructions(items)
    items["SHA256SUMS"] = "".join(c.digest(b)+"  "+k+"\n" for k,b in sorted(items.items())).encode()
    return items


def release(files):
    return old.release(files, kit=KIT, slots=SLOTS)


def validate(files, reference):
    """Extract both layers and exercise only the proposed, pinned synthetic tests."""
    c.require(release(files) == reference, "proposal differs from pinned technical proposal")
    with TemporaryDirectory(prefix="scope-rehearsal-") as tmp:
        root = Path(tmp)
        private = root / KIT
        public_dir = root / "replay"
        with ZipFile(BytesIO(old.archive({KIT+"/"+k:v for k,v in files.items()}))) as z:
            c.require(z.testzip() is None, "author ZIP")
            z.extractall(root)

        def run(folder, *argv):
            return subprocess.run([sys.executable, "-ISB", *argv], cwd=folder,
                                  check=True, stdout=subprocess.PIPE).stdout

        c.require(b"UNFILED" in run(private, "approval.py"), "author scope")
        c.require(b"53 logical files" in run(private, "check_public.py", "UPLOAD_ONLY",
                                           reference["index_sha256"], "--schema",
                                           str(HERE.parent / "osf_schema_v4.json")), "logical scope")
        for name in SLOTS.values():
            with ZipFile(private / "UPLOAD_ONLY" / name) as z:
                c.require(z.testzip() is None, name)
                z.extractall(public_dir)
        package = public_dir / c.BASE
        run(package, "test_public.py", "-q")
        run(package, "test_bindings.py", "-q")
        c.require(run(package,"synthetic.py") == (package / "SYNTHETIC_DATA.json").read_bytes(),
                  "changed synthetic analysis")
        # Run a separate, non-distributed check across both versions.
        summary = run(public_dir, str(HERE/"compare.py"), str(package))
        print(summary.decode().strip())
    print("Verified 29 fields, two revised uploads, one revised text, four unchanged ZIPs.")
    print("UNFILED proposal only. 11 unsigned decisions. No task access or measurement.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-parent", type=Path,
                        help="optional local author copy under an existing directory, fresh name only")
    args = parser.parse_args()
    c.require(sys.implementation.name == "cpython" and sys.version_info[:3] == (3,11,18), "CPython 3.11.18 required")
    files = packet()
    validate(files,c.read((HERE/"proposal.json").read_bytes()))
    if args.export_parent is not None:
        dest = args.export_parent.resolve(strict=True) / KIT
        c.require(dest.parent.is_dir() and not dest.exists() and not dest.is_symlink() and
                  not dest.with_suffix(".zip").exists() and not dest.with_suffix(".zip").is_symlink(),
                  "choose an unused destination")
        old.write(dest,files,kit=KIT)


if __name__ == "__main__":
    main()
