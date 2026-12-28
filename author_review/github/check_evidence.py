"""Offline checks for EVIDENCE.md. Never execute archive members."""
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

PAPER = Path(__file__).resolve().parents[2] / "paper"
TSE = PAPER / "xq6eu_tse"
ARCHIVES = PAPER / "caller_study/output/Intent"
WITNESS = "Statistics/Legacy/Witness/"


def check(condition, label):
    if not condition:
        raise ValueError(label)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def table(raw):
    return csv.DictReader(io.StringIO(raw.decode("utf-8")))


def reply(lines, index, request):
    launch, terminal = lines[2 * index - 2:2 * index]
    start, end = json.loads(launch), json.loads(terminal)
    check((start["i"], start["request"]) == (index, request), f"launch {index}")
    check(end["start"] == digest(launch) and end["result"]["finish"] == "stop", f"end {index}")
    letter = json.loads(end["result"]["reply"])
    check(letter in ("A", "B"), f"invalid choice at {index}")
    return letter


def p10(s8):
    panel = json.loads(s8.read("Statistics/Panel/panel.json"))["P10"]
    check(panel["setting"] == "keep_fragments" and panel["options"] == [False, True], "P10 options")
    for k in range(2):
        run = json.loads(s8.read(f"Inputs/Executions/P10-{k}.json"))
        calls = sorted(run["calls"], key=lambda r: r["index"])
        check([r["index"] for r in calls] == list(range(10)), "P10 coverage")
        check(all(r["selected"] == r["explicit"] for r in calls), "P10 explicit reference")
        mask = [a != b for a, b in (r["selected"] for r in calls)]
        check(mask[:2] == [False, True] and sum(mask[2:]) == 5, "P10 equal risk 5/16")
        check([v[1] for v in calls[3]["selected"]] == ["https://example.org/a",
                                                       "https://example.org/a#B"], "P10 fragment")

    # Each pair differs only in which probability row appears first.
    streams = {p: gzip.decompress(s8.read(f"Inputs/Runs/c22m{m}/result/panel/{p}.jsonl.gz")).splitlines()
               for p, m in (("olmo", 1), ("gemma", 1), ("rnj", 2))}
    pairs = {}
    for row in table(s8.read("Statistics/Prospective/main_ledger.csv")):
        if (row["pid"], row["arm"]) != ("P10", "posterior"):
            continue
        p, seq, first = row["profile"], int(row["sequence"]), int(row["first"])
        letter = reply(streams[p], seq, row["request"])
        choice = "AB".index(letter) ^ int(row["flip"])
        check((letter, choice) == (row["letter"], int(row["physical"])), "P10 mapping")
        pair = pairs.setdefault((p, row["rate"], row["menu"], row["flip"], row["obs"]), {})
        check(first not in pair, "duplicate order")
        pair[first] = (str(seq), str(choice))
    check(pairs["olmo", "9", "0", "1", "2"] == {0: ("1559", "0"), 1: ("1571", "1")}, "OLMo pair")
    check(len(pairs) == 24 and sum(v[0][1] != v[1][1] for v in pairs.values()) == 9, "P10 switches")

    def receipt(name, line):
        data = (TSE / f"evidence/{name}.jsonl").read_bytes().splitlines()
        r = json.loads(data[line - 1])
        check(r["pid"] == "P10" and r["sdist"] ==
              "5c8ac02a3027576174c2b61eb9a2170ba1b197cae767080771b6f1febda249a4", name)
        return r

    sites = receipt("assertions", 10)["report"]["files"]["tests/test_url.py"]["sites"]
    expected = set()
    for prefix, line0, line1, source in (("509c6e4a51b8", 1504, 1510, "upstream"),
                                         ("7af43a91af61", 1488, 1492, "upstream"),
                                         ("d69214a1f8d7", 1356, 1360, "cap")):
        a, b = sorted((v for v in sites if v["input_sha256"].startswith(prefix)), key=lambda v: v["line"])
        key = a["input_sha256"]
        check((a["line"], b["line"], a["mode"], b["mode"], b["input_sha256"]) ==
              (line0, line1, "omitted", "explicit1", key), prefix)
        target = [["value", "str", v["expected_sha256"]] for v in (a, b)]
        check(target[0] != target[1], "opposing expectations")
        record = receipt(source, 1 if source == "cap" else 10)
        check(record["clients"] == {k: v for k, v in run["client_files"].items()
                                    if k.endswith(".py")}, "same client files")
        for execution, order in zip(record["runs"], ([0, 1], [1, 0]), strict=True):
            values, = [row[1:] for row in execution["rows"] if row[0] == key]
            check(execution["order"] == order and values == [[t, t] for t in target], prefix)
        for (p, *_), v in pairs.items():
            expected.add((p, *v[0], *v[1], key, str(int(v[0][1] != v[1][1]))))
    links = list(table((TSE / "results/cap_links.csv").read_bytes()))
    fields = "profile first_seq first_file second_seq second_file input_sha256 opposing_change".split()
    check(len(links) == len(expected) == 72 and
          {tuple(r[f] for f in fields) for r in links} == expected, "P10 applications")
    print("P10 verified — 5/16 for each file, 9/24 switches and 27/72 changes across three URLs")


def kombu(s8):
    prompts = [s8.read(WITNESS + f"prompt{i}.txt").decode().splitlines() for i in range(2)]
    a, b = prompts
    check(a[1:3] == ["Mode A binds True when omitted.", "Mode B binds False when omitted."]
          and a[6].endswith("10%.") and b == a[:6] + [a[7], a[6]] + a[8:], "witness prompts")
    with ZipFile(io.BytesIO(s8.read("Inputs/witness-source.zip"))) as raw:
        rows = list(table(s8.read(WITNESS + "replies.csv")))
        for stream, model in (("c7", "qwen2.5-coder:7b"), ("a7", "qwen2.5:7b")):
            lines = gzip.decompress(raw.read(f"followup-data/prior-seven/{stream}.jsonl.gz")).splitlines()
            for i, position in enumerate((7148, 7122)):
                r, = [v for v in rows if v["model"] == model and int(v["prompt"]) == i]
                letter = reply(lines, position, r["requested_sha256"])
                check(int(r["position"]) == position and letter == r["choice"] == "BA"[i]
                      and r["setting"] == str(bool(i)), "witness reply")

    wires = {(r["probe"], r["setting"]): r for r in table(s8.read(WITNESS + "consumers.csv"))
             if r["decoder"] == "unpackb"}
    for order, name in ((1, "forward"), (-1, "reverse")):
        run = json.loads(s8.read(f"Statistics/Kombu/{name}.json"))
        check(run["commit"] == "4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476" and
              run["test"] == "ea756ec62a28cc12813a922cb7e9e6d202f404b184ee6c74d835603e5e8047b4" and
              run["data"]["versions"] == {"kombu": "5.6.0", "msgpack": "1.1.2"}, "Kombu pin")
        cases = run["data"]["records"][::order]
        check([c["case"] for c in cases] == ["upstream", "0", "1", "2", "3"], "Kombu probes")
        for c in cases:
            probe = c["case"]
            for obs, setting in zip(c["results"][::order], (True, False), strict=True):
                read = obs["decoded"]
                label = f"Kombu {name} probe {probe} setting {setting}"
                check(obs["binary_type"] is setting and
                      (read["value"] == c["expected"]) == (setting or probe not in {"0", "2"}), label)
                if probe == "upstream":
                    check(run["data"]["stored"]["value"] == c["expected"] and
                          obs["wire_length"] == (156 if setting else 158) and
                          obs["wire_sha256"] != run["stored_wire_sha256"], "Kombu fixture")
                    continue
                row = wires[probe, str(setting)]
                check(digest(bytes.fromhex(row["hex"])) == obs["wire_sha256"], "witness wire bytes")
                if probe == "0" and not setting:
                    check((read["status"], read["inner"]) == ("DecodeError", "UnicodeDecodeError"), label)
                if probe == "2":
                    nested = json.loads(row["read"])[1][1][0][1]
                    check(nested == (["bytes", "78797a"] if setting else ["str", "xyz"]), label)
    print("Kombu verified — two historical display pairs, both fixture matches, 4/4 vs 2/4 probes")


def starlette(s8):
    patch = list(table(s8.read("Inputs/Starlette/patch.csv")))
    check([(r["file"], r["line"]) for r in patch] == [("wsgi", "80"), ("requests", "94"),
                                                      ("requests", "115")], "Starlette sites")
    for r in patch:
        key = r["file"]
        check([r[f"{v}_matches_{t}"] for v in ("legacy", "compact") for t in ("before", "after")]
              == ["1", "0", "0", "1"], "Starlette edit")
        payload = {"example": 123} if key == "wsgi" else {"a": "123"}
        for version, space in (("0.27.2", ": "), ("0.28.0", ":")):
            body = json.dumps(payload, separators=(",", space)).encode()
            if version == "0.28.0":
                check(digest(body) == r["input_sha256"], "payload digest")
            for k in range(2):
                run = json.loads(s8.read(f"Statistics/HTTPX/{version}-{k}.json"))
                result, = [v for v in run["results"] if v["case"] == key]
                check(bytes.fromhex(result["body_hex"]) == body and result["decoded"] == payload, key)
    print("Starlette verified — three edited sites, two shorter bodies, unchanged decoded JSON")


def sample(s9):
    repo = "chord-observatory/choco"
    slot = list(table(s9.read("results/inventory.csv")))[263]
    check(slot["repo"] == repo and slot["commit"] == "af5651b25d5580d98ce447b2677fb3c9a02bbe23", "S9 slot")
    sites = {r["line"]: r["key"] for r in table(s9.read("results/sites.csv"))
             if r["repo"] == repo and r["panel"] == "A" and r["path"] == "tests/test_fengine.py"}
    fixtures = list(table(s9.read("results/A_fixtures.csv")))
    for line, prefix in (("143", "4832cf3d43"), ("177", "7e36654fd2")):
        check(sites[line].startswith(prefix), "S9 fixture")
        for split, choice, loss in (("payload", "L", "0"), ("file", "C", "1")):
            row, = [r for r in fixtures if (r["repo"], r["fixture"], r["split"]) == (repo, sites[line], split)]
            check((row["choice"], row["adaptive"]) == (choice, loss), split)
    print("S9 verified — two targets at slot 264 switch from legacy to compact under file holdout")


def archive(name, checksum):
    path = ARCHIVES / name
    check(digest(path.read_bytes()) == checksum, name)
    return ZipFile(path)


if __name__ == "__main__":
    with archive("S8_File.zip", "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023") as s8:
        p10(s8)
        kombu(s8)
        starlette(s8)
    with archive("S9_File.zip", "5091b426880e445850c788549dbffc9266faeab1027eb229bb37ba8c2087a6ed") as s9:
        sample(s9)
