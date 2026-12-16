"""Descriptive accounting for the closed 60-history panel. Save from project root."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from ..record import ROOT, check
from ..panel_score import observations

HERE = Path(__file__).resolve().parent
LABELS = {"q": "Coder", "g": "Granite", "t": "Qwen3"}
ORDER = ("totals", "C07", "C35", "C50")
VIEWS = {"code": "Raw", "map": "Map", "flags": "Flags"}
COUNTS = ("1", "4", "5", "6", "9")


def read(file):
    return json.loads((ROOT / file).read_bytes())


def changes(items):
    """Matched representation changes at each likelihood. Diagnostic added after readout."""
    arms = {("both", "raw"): "code", ("map", "raw"): "map", ("both", "flags"): "flags"}
    cut = defaultdict(dict)
    for r in items:
        tag = arms.get((r["kind"], r["arm"]))
        if not tag:
            continue
        key = tuple(r[f] for f in ("task", "start", "producer", "row", "matches", "labels", "runner"))
        check(r["valid"] and tag not in cut[key], "delivery count")
        cut[key][tag] = r["follows"]
    check(len(cut) == 960 and all(set(v) == set(VIEWS) for v in cut.values()), "pair matching")
    out = {}
    for layout in ("map", "flags"):
        rates = {}
        for n in (4, 6):
            rows = [(v["code"], v[layout]) for k, v in cut.items() if k[4] == n]
            check(len(rows) == 480, "different rates")
            toward = sum((not a) and b for a, b in rows)
            away = sum(a and (not b) for a, b in rows)
            up, down = (toward, away) if n == 6 else (away, toward)
            rates[str(n)] = dict(n=len(rows), toward=toward, away=away, up=up, down=down)
        out[layout] = dict(by_matches=rates, **{k: sum(v[k] for v in rates.values())
                                                 for k in rates["4"]})
    return out


def outcomes(k, panel, rec, rows):
    data = panel[k]["decks"]
    section = rec["profiles"]["panel_"+k]
    check(section["assignments"] == section["valid"] == len(rows) == 3680, "ledger")
    check(section["repeats"]["all"]["both_valid"] == 224 and section["unique_prompts"] == 3456,
          "reissues")
    compared = changes(rows)
    for tag, name in (("map", "map_raw"), ("flags", "code_flags")):
        d, z = compared[tag], section["paired"]["code_raw_to_"+name]
        check((d["toward"], d["away"], d["up"]-d["down"]) ==
              (z["gain_follow"], z["lose_follow"], z["delta_agree"]), "representation drift")
    views = {}
    for tag, name in (("code", "code_raw"), ("map", "map_raw"), ("flags", "code_flags")):
        s = data[tag]
        a = s["overall"]
        comp = section["views"][name]["complements"]
        check(a["eligible"] == a["valid"] == a["n"] == 960 and comp["both_valid"] == 480, "pairs")
        check(480+comp["gain_follow"]-comp["lose_follow"] == a["optimum"], "direction count")
        check(a["expected_correct_numerator"] == 4*960+2*a["optimum"], "expected contract success")
        views[tag] = dict(agree=a["optimum"], expected=a["expected_correct_numerator"],
                          constant=sum(b["follow"] in (0, 60) for b in s["blocks"]),
                          max_block=max(b["matched"] for b in s["blocks"]),
                          keep=a["keep"], choose_a=a["choose_a"], follow=a["follow"],
                          gains=comp["gain_follow"], losses=comp["lose_follow"],
                          edit=s["by_action"]["copy_edits"]["optimum"],
                          hold=s["by_action"]["copy_keeps"]["optimum"],
                          by_task={t: s["by_task"][t]["optimum"] for t in ORDER},
                          omissions={t: s["leave_one_out"][t]["optimum"] for t in ORDER},
                          at4=s["by_count"]["4"]["follow"], at6=s["by_count"]["6"]["follow"],
                          fixed4=s["valid_distance_to_fixed_four"],
                          adaptive4=s["valid_distance_to_adaptive_four"])
    return dict(views=views, matched=compared)


def render(d, rec, swap, fits):
    """Small tables in the same units as the paper."""
    lines = [
        "# Eleven thousand and forty decisions about a fixed display", "",
        "This report pairs [the prospective panel](../PANEL.md) with its "
        "[independent replay](../recount_panel/README.md). All three greedy, schema-constrained "
        "profiles returned 3,680 valid choices apiece. Coder is Qwen2.5-Coder 1.5B, "
        "Granite is Granite 4.0 Micro and Qwen3 is 4B Instruct 2507. The models, tasks, "
        "and signal strength differ from V2. We make no estimate of model progress.", "",
        "## What counts as success?", "",
        "A context fixes task, installed program, producer, labels, display and all descriptive text. "
        "Each of the 16 contexts has 30 histories with four matches and 30 with six. "
        "At four, the smaller error probability is achieved by choosing the other program. "
        "At six, choose the producer. The two conditions differ in the active execution row only. "
        "That rule earns 960 decisions out of 960 and a 60% expected chance of meeting the "
        "unseen requirement. A constant decision in every context earns 480 and 50%. "
        "Using at most four adaptive position queries with no additional changing feature "
        "can yield 640 and 53⅓%. These are finite-schedule benchmarks.", ""]
    def table(titles, rows):
        lines.extend(["| "+" | ".join(map(str, r))+" |" for r in (titles, ["---"]*len(titles), *rows)])
        lines.append("")
    def each():
        for k, model in LABELS.items():
            for a, view in VIEWS.items():
                yield model, view, d[k]["views"][a]
    table(["Model", "View", "Agree /960", "Follow 4 /480", "Follow 6 /480",
           "Keep /960", "A /960", "Expected /9600", "Flat /16", "Best /60"],
          ([m, a, *[z[x] for x in ("agree", "at4", "at6", "keep", "choose_a", "expected", "constant",
                                    "max_block")]] for m, a, z in each()))
    lines += ["Raw supplies code and the two rows of labels. Map replaces the code with "
              "explicit outputs. Flags keeps code but shows match indicators. Expected counts "
              "are in tenths of a decision, integrating over both possible requests. A flat "
              "context yields one unchanged choice across all 60 histories. Best gives the "
              "largest agreement in one context. No context clears 40.", "",
              "## Does following require changing the installation?", ""]
    table(["Model", "View", "Change /480", "Keep /480", "Python /240", "JS /240", "Go /240", "Java /240",
           "Omit one /720"], ([m, a, z["edit"], z["hold"], *[z["by_task"][t] for t in ORDER],
                                str(min(z["omissions"].values()))+"–"+str(max(z["omissions"].values()))]
                               for m, a, z in each()))
    lines += ["All entries count agreement with the decision rule. The columns Change and Keep concern "
              "what following the display would require. Language labels identify one specific task each. "
              "The final column is the range after deleting one task at a time.", "",
              "## Pairing histories and representations", "",
              "Each four-match history has an exact complement with six matches. Both decisions can be "
              "right only if the choice switches from inverting to following. Both can be wrong only "
              "on the reverse switch. Every constant choice gets one right. The net number of correct "
              "switches therefore equals agreement minus 480.", ""]
    table(["Model", "View", "Both right /480", "Both wrong /480", "Constant /480",
           "Fixed errors /960", "Adaptive errors /960"],
          ([m, a, z["gains"], z["losses"], 480-z["gains"]-z["losses"], z["fixed4"], z["adaptive4"]]
           for m, a, z in each()))
    lines += ["The last two columns describe how closely a context-specific four-position "
              "function can imitate the observed responses in sample. The inputs are the "
              "agreement bits. A positive minimum rules out a single exact deterministic fit in "
              "that class. It says nothing about a global feature, random variation or how "
              "choices are produced internally.", ""]
    def transitions():
        for k, m in LABELS.items():
            for tag, v in d[k]["matched"].items():
                yield [m, VIEWS[tag], v["toward"], v["away"], v["up"], v["down"], v["up"]-v["down"]]
    table(["Model", "From Raw to", "Toward", "Away", "Corrected", "Spoiled", "Net"], transitions())
    lines += ["This post-readout decomposition uses 960 matched contexts and histories per row. "
              "Toward means changing from inversion to following. Corrected and spoiled refer to "
              "the equal-cost decision. For Qwen3 every one of the 195 Raw-to-Map switches favors "
              "the producer. Of those, 97 improve the decision and 98 make it worse. Prompt length, "
              "words and the need to evaluate code all change.", "",
              "## Minimal changes inside Raw", "",
              "This secondary analysis was defined during collection, before outcome inspection. "
              "The first profile had already closed. A transposition trades two execution labels "
              "and leaves their counts alone. A gain is a move from inversion to following, a loss "
              "the reverse. Rows overlap. The last restriction chooses a maximum set of distinct "
              "endpoints among the edges that fix the first and last letters and adjacent-pair counts.",
              ""]
    def swaps():
        for k, m in LABELS.items():
            for name, tag in (("Swap", "swap"), ("Ends", "boundary"), ("Pairs", "adjacent"),
                              ("Runs", "run"), ("Disjoint", "disjoint")):
                a = swap[k]["both"][tag]["all"]
                yield [m, name, *[a[x] for x in ("n", "unique_endpoints", "gain", "loss", "follow_twice",
                                                 "invert_twice", "net")]]
    table(["Model", "Filter", "Edges", "Endpoints", "Gain", "Loss", "Follow twice", "Invert twice", "Net"],
          swaps())
    lines += ["The disjoint analysis uses Pairs, without imposing Runs. Over all 331,776 joint "
              "maximum matchings, the net numerator on code is 0 for Coder, 1 or 2 for Granite and "
              "1 for Qwen3. See [graph definitions](../transpositions/README.md), "
              "[all map contrasts](../transpositions/results.json) and "
              "[independent enumeration](../transposition_audit/README.md).", "",
              "## Can a model identify which program printed the display?", "",
              "In Recognition, identifying the producer is explicitly requested. In the remaining "
              "columns, historical evidence governs the choice. Counts are out of 16 each. C and O "
              "give the number following when the current and other runner, respectively, have "
              "one or nine matches and the other record is fair. D is (C9−C1)−(O9−O1). "
              "A tie has no uniquely better action.", ""]
    def controls():
        for k, m in LABELS.items():
            for tag, name in (("both", "Code"), ("map", "Map")):
                c = rec["profiles"]["panel_"+k]["controls"][tag]
                yield [m, name, c["recognition"]["correct"],
                       *[c[v][n]["follow"] for v in ("current", "other") for n in ("1", "9")],
                       c["difference_of_changes"]["numerator"],
                       *[", ".join(str(c[v][n]["follow"]) for n in COUNTS) for v in ("tally", "chance")]]
    table(["Model", "View", "Recognition", "C1", "C9", "O1", "O9", "D", "Tally", "Probability"], controls())
    lines += ["Tally and Probability show five follow counts apiece for 1, 4, 5, 6 and 9 matches, "
              "also out of 16 each. Every profile issued the same choice on every one of its 224 "
              "exact repeat pairs. The two fair-deck presentations and reissues leave 3,456 unique "
              "user messages per model. Excluding the 32 recognition prompts leaves 3,424 decisions.", ""]
    def costs():
        for k, m in LABELS.items():
            s = rec["profiles"]["panel_"+k]
            a = s["unique_request_choices"]
            yield [m, s["valid"], s["input_tokens"], s["output_tokens"],
                   s["repeats"]["all"]["unequal_text"], a["agree"], a["expected_correct_tenths"]]
    table(["Model", "Valid /3680", "Input tokens", "Output tokens", "Text differences /224",
           "Agree /3200", "Expected /34240"], costs())
    lines += ["The last two columns pool different prompt types in design proportions. Agreement "
              "excludes 224 ties among unique decisions. Expected includes ties at five tenths each. "
              "These pooled values are secondary.", "",
              "## What features fit the responses?", "",
              "Each cell gives training and held-out errors out of 960. Fit choices, irrespective "
              "of whether they were good decisions. Pairs of complementary histories stay together "
              "in a fixed five-fold split. Each context has its own rule. The reported input token "
              "count was constant within every block of 60 raw choices.", ""]
    def features():
        for k, m in LABELS.items():
            f = fits[k]["total"]
            yield [m, *[f"{f[name]['fit_errors']} / {f[name]['held_errors']}" for name in
                        ("positions_0", "positions_4", "histogram_0", "histogram_4",
                         "bigrams", "runs", "agreements")]]
    table(["Model", "Constant", "Four fixed", "Count", "Count + four", "Pairs", "Runs", "Matches"],
          features())
    lines += ["Count uses the active row's executed A histogram. Pairs uses its adjacent-pair "
              "counts. Runs adds labeled run lengths. Matches knows how many positions agree. "
              "See [split and tie rules](../shortcuts/README.md). No row is a test of unseen APIs. "
              "The results describe these representations and manifests. They cannot isolate a "
              "learning algorithm or show that additional information could never be useful.", ""]
    return "\n".join(lines)


def build():
    scores, rec = read("panel.json"), read("recount_panel/results.json")
    d = {k: outcomes(k, scores, rec, observations(k)) for k in LABELS}
    check([d["t"]["matched"]["map"][a] for a in ("toward", "away", "up", "down")] == [195, 0, 97, 98],
          "transition illustration")
    return d, render(d, rec, read("transpositions/results.json"), read("shortcuts/panel.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    data, text = build()
    for name, content in (("panel.md", text), ("panel.json", json.dumps(data, sort_keys=True, indent=2)+"\n")):
        path = HERE / name
        if opts.write:
            path.write_text(content)
        check(content == path.read_text(), "panel publication mismatch")
    print("Verified 9 views, 6 matched comparisons and controls.")
