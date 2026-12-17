"""Bind each numerical statement to a stable name and a verifiable record."""
import csv
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
S = "summary.json"
I = "resampling.json"
R = "subsets.json"
MATRIX = "matched.json"
FINITE = "finite.json"
SCREEN = "agreement.json"
STAKES = "stakes.json"
FORMATTING = "formatting.json"
FALLBACK = "fallback.json"
MENUS = "menus.json"
FRESH = "fresh.json"
JOINT = "combined.json"
SELECTION = "selection.json"
HOLDOUT = "holdout.json"
PROJECTION = "projection.json"
CUES = "cues.json"
RELIABILITY = "reliability.json"
USAGE = "test_usage.json"
BUFFER = "buffer.json"
BUFFER_LINK = "buffer_choices.csv"
DISPLAY = "display.json"
CHANGES = "replacements.json"
Q = "pickrelease_t"
M = "pickrelease_m"
LIT = "release_t"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def editions(meta):
    """Require both editions in a checkout and exactly the declared one in an export."""
    version = meta.get("distributed_edition")
    require(version in (None,"article","review"),"unknown distributed edition")
    named = version!="review"
    require(bool(meta["authors"])==named and bool(meta["repository"])==named,
            "inconsistent byline or project URL")
    return ("article","review") if version is None else (version,)


def show(x, digits=2):
    number = Decimal(str(x)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    return f"{number:.{digits}f}"


def load(name):
    path = RESULTS / name
    if name.endswith(".csv"):
        with path.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    return json.loads(path.read_bytes())


class Ledger:
    def __init__(self):
        self.sources = {name: load(name) for name in (S, I, R, MATRIX, FINITE, SCREEN, STAKES,
                                                       FORMATTING, FALLBACK, MENUS, FRESH, JOINT, SELECTION, HOLDOUT, PROJECTION, CUES, RELIABILITY, USAGE,
                                                       BUFFER, BUFFER_LINK, DISPLAY, CHANGES,
                                                       "installations.csv", "callers.csv")}
        self.items = {}

    def get(self, filename, path):
        node = self.sources[filename]
        for key in path.split("."):
            node = node[int(key)] if isinstance(node, list) else node[key]
        return node

    def add(self, name, amount, unit, locator, base=None, fmt=None, rule="identity"):
        require(name not in self.items, "duplicate id " + name)
        if base is not None:
            require(base > 0 and 0 <= amount <= base, "bad denominator " + name)
        if fmt == "one":
            require(amount == 1, "singular number")
        display = {"one": "one"}.get(fmt)
        if display is None:
            display = (show(amount, fmt) if isinstance(fmt, int) else
                       format(amount, ",") if fmt == "commas" else str(amount))
        self.items[name] = dict(value=amount, unit=unit, denominator=base, display=display,
                                source=locator, operation=rule)

    def bind(self, prefix, unit, keys, base=None, filename=S, fmt=None):
        for name, field in keys.items():
            path = ".".join(filter(None, (prefix, field)))
            value = self.get(filename, path)
            self.add(name, value, unit, f"{filename}#{path}", base, fmt)


def population(book):
    s = book.sources[S]
    bind, add = book.bind, book.add
    bind("frame", "distributions", dict(frame="frame", pair_frame="pairs",
                                        eligible="eligible", n="n"))
    bind("frame", "selected sites", {k: k for k in ("layout", "none", "tree", "methods",
                                                  "constructors")}, s["frame"]["n"])
    bind("frame", "candidate parameters", dict(candidates="candidates"))
    bind("frame", "repository namespaces", dict(namespaces="namespaces"))
    bind("frame", "MiB per archive", dict(cap="cap"))
    for name, prefix in (("click", "click"), ("msgpack", "msg")):
        data = [r for r in book.sources["installations.csv"] if r["project"] == name]
        require(len(data) == 1, "version keys")
        for side in ("old", "new"):
            field = side + "_version"
            add(prefix + "_" + side, data[0][field], "version", f"installations.csv#{name}.{field}")
    catalog = s["inventory"]
    release = [k for k in catalog if "release" in k]
    dev = [k for k in catalog if "dev" in k]
    require(len(release) == len(dev) == 6 and len(set(dev + release)) == 12, "rosters")
    for code, field in (("planned", "planned"), ("observed", "responses"), ("unstarted", "unstarted")):
        add(code, sum(catalog[k][field] for k in release), "release trials",
            S + "#inventory.*release*." + field, fmt="commas", rule="sum by roster")
    add("dev", sum(catalog[k]["responses"] for k in dev), "development trials",
        S + "#inventory.*dev*.responses", rule="sum by roster")
    bind("inventory.dev_t.fixtures", "development trials", dict(dev_t="unmatched"),
         catalog["dev_t"]["responses"])
    bind("inventory." + Q, "trials per complete series", dict(series_n="planned"))
    bind("inventory." + Q, "version", dict(ollama="runtime"))
    bind("inventory." + Q + ".options", "tokens", dict(limit="num_predict", ctx="num_ctx"),
         fmt="commas")
    bind("", "seed", dict(seed="seed"))
    bind("", "bootstrap samples", dict(draws="draws"), fmt="commas")


def explicit(book):
    bind, add = book.bind, book.add
    d = "profiles." + Q + ".all.direct"
    p = "diagnostics." + Q
    a = "interfaces.pickrelease_t_vs_release_t.direct"
    n, count = book.get(S, d+".projects"), book.get(S, d+".pairs")
    bind(d, "opposite-order pairs", dict(pairs="pairs"))
    add("direct_n", 2*count, "prompts per task", S+"#"+d+".pairs", rule="two prompts in each pair")
    bind(d, "orders", dict(q_keep="first", q_change="second", d_both="both"), count)
    add("q_errors", 2*count-book.get(S, d+".hits"), "orders", S+"#"+d, 2*count,
        rule="2 * pairs - hits")
    bind(d, "installations", dict(q_pass="passed"), n)
    bind(p, "installations", dict(q_forced="from_margins.0", d_any="projects.direct.at_least_one"), n)
    bind(p+".by_start", "orders per direction", dict(direction_n="old_to_new.orders"))
    k = book.items["direction_n"]["value"]
    bind(p+".by_start", "switch orders", dict(switch_forward="old_to_new.change",
                                               switch_back="new_to_old.change"), k)
    bind("profiles", "installations", dict(q_literal="release_t.all.direct.passed",
        q_recovered="release_t_read.all.direct.passed"), n)
    bind(a+".all", "installations", dict(gain="gain", loss="loss", both_interfaces="both",
                                         neither_interface="neither"), n)
    for key, name in (("invalid_blocks", "some_unusable"), ("usable_blocks", "all_usable")):
        value = sum(book.get(S, a+"."+name).values())
        add(key, value, "installations", S+"#"+a+"."+name, n, rule="sum four cells")
    bind(a+".all_usable", "installations", dict(usable_gains="gain"),
         book.items["usable_blocks"]["value"])
    bind("profiles.release_t.all.direct", "literal replies", dict(d_invalid="invalid_answers"), 2*count)
    bind("errors.release_t.direct", "unmatched literal replies", dict(d_other="other_scalar.n"),
         book.items["d_invalid"]["value"])
    path = LIT + ".direct.primary"
    bind(path, "installations", dict(all_credit="credit_pass", fixed_lookup="consistent_pass"),
         n, filename=FORMATTING)
    add("error_sites", n-book.get(FORMATTING, path+".credit_pass"), "installations",
        FORMATTING+"#"+path, n, rule="sites minus those passing after credit for every rejection")
    bind(path, "recognized but incorrect literals", dict(wrong_valid="errors"),
         2*count, filename=FORMATTING)
    require(book.get(FORMATTING, path+".observed_pass") == book.items["q_literal"]["value"] and
            book.get(FORMATTING, path+".rejected") == book.items["d_invalid"]["value"] and
            book.get(FORMATTING, path+".lookup_pass") == book.items["fixed_lookup"]["value"],
            "optimistic literal interpretation")
    bind(LIT+".keep", "explicit orders", dict(fallback_hits="direct_hits"), 2*count, filename=FALLBACK)
    bind(LIT+".keep", "orders per action", dict(fallback_keep="keep", fallback_switch="change"),
         count, filename=FALLBACK)
    bind("profiles."+LIT+"_read.all.direct", "orders per action",
         dict(read_keep="first", read_switch="second"), count)
    require(book.get(FALLBACK, LIT+".keep.direct_hits") == book.get(S, "profiles."+LIT+"_read.all.direct.hits")
            and book.items["fallback_switch"]["value"] < 3*count/4 <= book.items["read_switch"]["value"]
            and min(book.items[k]["value"] for k in ("read_keep","fallback_keep")) >= 3*count/4,
            "fallback control comparison")
    bind("structured_t-minus-strict_t.all_four.namespace", "percentage points",
         dict(interface_delta="estimate", interface_lo="percentiles.0", interface_hi="percentiles.1"),
         filename=I, fmt=2)
    bind("structured_t-minus-recovered_t.all_four.namespace", "percentage points",
         dict(secondary_delta="estimate"), filename=I, fmt=2)


def evidence(book):
    e = "profiles." + Q + ".all.evidence"
    sub = "profiles." + Q + ".given_direct.evidence"
    n, count = book.get(S, e+".projects"), book.get(S, e+".pairs")
    bind, add = book.bind, book.add
    for stat in ("prompt", "pair", "installation"):
        bind(Q+"_"+stat+".namespace", "percentage points", {
            "ex_"+stat: "estimate", "ex_"+stat+"_lo": "percentiles.0",
            "ex_"+stat+"_hi": "percentiles.1"}, filename=FINITE, fmt=2)
    bind(Q+"_gain.project", "percentage points", dict(ex_lo="percentiles.0", ex_hi="percentiles.1"),
         filename=FINITE, fmt=2)
    root = Q+".all"
    bind(root+".cells.BA", "matched installations", dict(ba_order="explicit", ba_evidence="inferred",
         ba_keep="orders.keep", ba_switch="orders.change"), n, filename=MATRIX)
    bind(root+".cells.AB", "matched installations", dict(ab_order="explicit", ab_evidence="inferred"),
         n, filename=MATRIX)
    bind(LIT+".all.cells.BA", "matched installations", dict(value_ba_direct="explicit",
         value_ba_inferred="inferred", value_ba_both="both"), n, filename=MATRIX)
    bind(root+".pooled", "matched decisions", dict(matched_order_only="explicit_only"),
         2*count, filename=MATRIX)
    require(book.get(MATRIX, root+".pooled.inferred_only") == 0, "nested successes")
    bind(root+".patterns.evidence", "installations", dict(display_always="first_target",
         b_always="only_B"), n, filename=MATRIX)
    require(book.get(MATRIX, root+".cells.BA.explicit_only_cell_pass") == 0 and
            book.get(MATRIX, root+".cells.BA.explicit") == book.get(S, "profiles."+Q+".all.direct.passed")
            and book.get(MATRIX, root+".cells.BA.replies.BB") +
            book.get(MATRIX, root+".cells.BA.replies.AB") == n, "display B, best A")
    require(book.get(MATRIX, root+".patterns.evidence.first_target") +
            book.get(MATRIX, root+".patterns.evidence.only_B") == book.get(S, e+".two_collisions"),
            "forms of repeated response")
    bind(e, "prompt decisions", dict(h_hits="hits", h_preserves="preserves", h_follows="follows"),
         2*count)
    bind(e, "prompts per deck condition", dict(h_high="first", h_low="second"), count)
    bind(Q+".sites", "installations missing one inference", dict(one_miss="histogram.1"),
         n, filename=CHANGES)
    bind(Q+".sites", "visible evidence answers to correct", dict(to_match="minimum"),
         2*count, filename=CHANGES)
    require(book.get(CHANGES,Q+".sites.target")==book.items["q_pass"]["value"],
            "wrong explicit target in correction calculation")
    bind(Q+".mask", "visible decisions compared with the masked reply",
         dict(mask_gain="better", mask_loss="worse"), 2*count, filename=DISPLAY)
    for condition in ("high", "low"):
        bind(Q+".conditions."+condition, "decisions per display group",
             {condition+"_match":"aligned.K", condition+"_differ":"different.K"}, n, filename=DISPLAY)
    bind(e, "evidence pairs", dict(h_both="both", h_wrong="opposite", h_equal="exact",
                                   h_mask="same_text_mask"), count)
    add("h_disagree", count-book.get(S, e+".exact"), "evidence pairs", S+"#"+e, count,
        rule="pairs - exact")
    bind(e, "installations", dict(collision_one="one_collision", collision_two="two_collisions"), n)
    bind(e, "installations", dict(h_pass="passed"), n)
    bind(e, "installations", dict(sole="no_collision"), n, fmt="one")
    bind(e, "percent expected agreement", dict(oracle_mean="ceiling_mass_pp", raw_mean="raw_mass_pp"),
         fmt=2)
    bind("diagnostics.pickrelease_t.projects.evidence", "installations",
         dict(h_any="at_least_one", h_pack_max="from_pairs.1"), n)
    bind(sub, "evidence pairs in the explicit pass subset", dict(conditional_n="pairs"))
    bind(sub, "evidence pairs in the explicit pass subset", dict(conditional_both="both",
        conditional_wrong="opposite", conditional_same="same"), book.get(S, sub+".pairs"))
    bind(sub, "percent expected agreement", dict(conditional_mean="raw_mass_pp"), fmt=1)
    prefix = "profiles.release_t.all.evidence"
    for key, field in (("coverage_loss", "coverage_pp"), ("strict_loss", "difference_pp")):
        add(key, -book.get(S, prefix+"."+field), "percentage points lost",
            S+"#"+prefix+"."+field, fmt=2, rule="negated signed difference")
    bind(prefix, "percentage points", dict(alignment_gain="alignment_pp"), fmt=2)
    bind("decoder.pickrelease_t.evidence.maps", "percent expected agreement",
         dict(physical_mean="value.mean", global_mean="BA.mean"), fmt=2)
    bind("cards.1", "installations",
         dict(first_card="first.both", single_min="both_range.0", single_max="both_range.1"), n)


def screening(book):
    bind = book.bind
    for series, tag in ((Q, "letter"), (LIT, "literal")):
        for task, unit in (("direct", "order"), ("evidence", "deck")):
            base = series+"."+task+".labels"
            count = book.get(SCREEN, base+".groups")
            require(count == book.items["pairs"]["value"], "one label comparison per condition")
            prefix = tag+"_"+unit
            bind(base, "conditions with a common choice", {prefix+"_kept": "covered"},
                 count, filename=SCREEN)
            bind(base, "optimal choices among retained conditions", {prefix+"_best": "right"},
                 book.get(SCREEN, base+".covered"), filename=SCREEN)
    stable = book.get(SCREEN, Q+".evidence.labels.components")
    require(stable["high"]["reversed"] == stable["low"]["right"] == 0,
            "agreement selects the display")
    require(book.get(SCREEN, Q+".direct.labels.reversed") == 0, "accepted direct orders")
    bind(Q+".evidence.labels", "suboptimal retained conditions", dict(letter_deck_wrong="reversed"),
         book.get(SCREEN, Q+".evidence.labels.covered"), filename=SCREEN)
    incorrect = book.get(SCREEN, LIT+".direct.labels")
    require(incorrect["reversed"] == incorrect["components"]["change"]["reversed"],
            "literal errors occur on switches")
    bind(LIT+".direct.labels", "wrong retained orders", dict(literal_order_wrong="reversed"),
         incorrect["covered"], filename=SCREEN)


def loss_sensitivity(book):
    root = "series."+Q
    d = book.get(STAKES, root)
    require(d["n"] == book.items["pairs"]["value"] and
            d["separable"] == book.items["h_disagree"]["value"], "separable pairs")
    require(Fraction(d["gains"]) == Fraction(d["separable"], d["n"]), "value ratio")
    book.bind(root, "prior probability of a keep request", dict(crossing="crossing"), filename=STAKES)
    for prior, suffix in (("1/5", "rare"), ("4/5", "often")):
        gap = Fraction(d["prior"][prior]["gap"])*100
        book.add("prior_"+suffix, float(gap), "percentage points", STAKES+"#"+root+".prior."+
                 prior+".gap", fmt=2, rule="convert rational to percentage points")


def execution(book):
    bind, add = book.bind, book.add
    traces = book.sources["callers.csv"]
    paired = {(r["project"], r["probe"]) for r in traces}
    require(len(traces) == len(paired)*2, "duplicated call directions")
    add("caller_packages", len({p for p, _ in paired}), "packages", "callers.csv#project",
        rule="distinct")
    add("input_n", len(paired), "inputs", "callers.csv#project,probe", rule="distinct pairs")
    bind("callers.controls", "base files", dict(source_n="members"))
    bind("callers.controls", "negative source controls", dict(negative_controls="wrong_literal_rejected"))
    n = book.items["n"]["value"]
    bind("pooled", "packages", dict(usage_n="either"), n, filename=USAGE)
    bind("pooled", "packages", dict(usage_two="both"), n, filename=USAGE,fmt="one")
    for group,label in (("either","inside"),("neither","outside")):
        for profile,voice in ((Q,"letter"),(LIT,"literal")):
            key = "series."+group+"."+profile+".direct"
            size = book.get(USAGE,key+".installed")
            require(size==(book.items["usage_n"]["value"] if label=="inside"
                           else n-book.items["usage_n"]["value"]),"test subset size")
            if voice=="letter" and label=="outside":
                bind(key,"packages",dict(usage_rest="installed"),n,filename=USAGE)
            bind(key,"packages",{"usage_"+label+"_"+voice:"passes"},size,filename=USAGE)
    limit = book.get(BUFFER,"planned")
    bind("", "MessagePack invocations", dict(buffer_calls="usable"), limit, filename=BUFFER)
    choices = [r for r in book.sources[BUFFER_LINK] if r["series"]==Q and r["task"]=="evidence"]
    require(len(choices)==4 and all(r["file"] for r in choices),"four linked letter replies")
    for name,key in (("buffer_shared","shared"),("buffer_fixed","bytes")):
        add(name, sum(int(r[key]) for r in choices), "accepted file choices",
            BUFFER_LINK+"#"+key, len(choices), rule="sum for Qwen3 letters on visible decks")
    bind("callers.coverage", "calls", dict(calls="calls"))
    coverage = book.sources[S]["callers"]["coverage"]
    require(coverage["calls"] % len(paired) == 0, "calls per input")
    bind("", "fresh processes", dict(fresh_n="completed"), filename=FRESH)
    bind("", "fresh processes", dict(fresh_equal="exact"), book.get(FRESH,"completed"), filename=FRESH)
    require(coverage["calls"] == book.get(FRESH,"planned") == book.get(FRESH,"completed"),
            "replication denominator")
    add("cells", coverage["calls"]//len(paired), "calls per input", S+"#callers.coverage.calls",
        rule="divide by distinct input count")
    bind("callers.coverage", "calls", dict(traced="traced"), coverage["calls"])
    bind("callers.local_totals", "recorded target entries", dict(observed_entries="events"))
    bind("callers.local_totals", "calls", dict(repeated_entries="multiple"), coverage["traced"])
    bind("callers.local_totals", "one-base comparisons", dict(six_cells="all_sides",
         six_extra="extra_sides", six_distinct="all_distinct"))
    bind("callers.local_totals", "one-base comparisons with six normal returns",
         dict(six_returns="returns", six_return_hits="returns_distinct"))
    bind("callers.outcomes", "input-direction combinations", dict(test_both="both", test_keep="keep_only"),
         book.get(S, "callers.outcomes.n"))
    bind("callers.coverage", "override comparisons", dict(stable="stable_overrides"),
         coverage["tested_overrides"])
    for name in ("different", "same", "incomplete"):
        bind("callers.coverage", "inputs", {name: name}, len(paired))
    add("complete_inputs", len(paired)-coverage["incomplete"], "inputs", S+"#callers.coverage",
        len(paired), rule="inputs - incomplete")
    bind("callers.outcomes", "input-direction combinations",
         dict(directions="n", same_n="same", different_n="different"))
    bind("callers.outcomes", "input-direction combinations", dict(local_distinct="override_distinct"),
         book.get(S, "callers.outcomes.n"))
    bind("callers.coverage", "input-direction combinations", dict(different_success="different_matches"),
         coverage["different"]*2)
    add("spoiled", 2*coverage["same"]-coverage["same_matches"], "input-direction combinations",
        S+"#callers.coverage", 2*coverage["same"], rule="2 * same - same_matches")
    bind("callers.outcomes", "package-directions", dict(suite_keep="unit_keep_only",
         suite_switch="unit_switch_only", suite_both="unit_both", suite_neither="unit_neither"),
         book.get(S, "callers.outcomes.package_directions"))
    prefix = "joined.pickrelease_t"
    bind(prefix, "returning inputs", dict(returning="returning_inputs"))
    bind(prefix, "packages with a returning input", dict(working_packages="packages"))
    bind(prefix, "packages with a returning input", dict(join_packages="packages_all_direct_match",
         join_letters="packages_all_direct", witness_suites="packages_possible",
         witness_yes="packages_witnessed"),
         book.get(S, prefix+".packages"))
    bind("joined.release_t", "packages with a returning input",
         dict(join_literals="packages_all_direct", witness_lit="packages_witnessed"),
         book.get(S, prefix+".packages"))
    bind(prefix, "remaining packages", dict(outside="outside"))
    bind(prefix, "remaining packages", dict(outside_letter="outside_direct"), book.get(S, prefix+".outside"))
    bind("joined.release_t", "remaining packages", dict(outside_literal="outside_direct"),
         book.get(S, prefix+".outside"))
    total = book.get(S, prefix+".returning_inputs")
    bind(prefix, "returning inputs", dict(join_intended="both_change", join_equivalent="both_match",
                                          join_both="intended_match", witness_inputs="witnessed"), total)
    bind("joined.pickrelease_m", "returning inputs", dict(min_match="both_match"), total)


def followup(book):
    bind,add = book.bind,book.add
    n, pairs = (book.items[x]["value"] for x in ("n","pairs"))
    exp,vis = Q+".direct.shared",Q+".evidence.shared"
    require(book.get(JOINT,exp+".label_hits.B")==pairs and
            book.get(JOINT,exp+".label_hits.A")==book.items["letter_order_kept"]["value"] and
            book.get(JOINT,exp+".agreed_wrong")==0,"perfect B results fix selective accuracy")
    bind(exp+".label_hits","orders with B as target",dict(perfect_b="B"),pairs,JOINT)
    path = "profiles."+Q+".all.direct.hits"
    add("random_menu",100*book.get(S,path)/(pairs*2),"percent optimal under random labeling",
        S+"#"+path,fmt=2,rule="percent of individual replies under uniform labeling")
    bind(exp+".rules.ODOO","orders with both responses",dict(tie_direct="hits"),pairs,JOINT)
    bind(vis+".rules.ODOO","decks with both responses",dict(tie_evidence="hits"),pairs,JOINT)
    bind(Q+".evidence.fitted.text","installations with two optimal decisions",
         dict(joint_sites="complete"),n,JOINT)
    bind(Q+".evidence.fitted.text","percent expected agreement",dict(joint_mean="mean_pct"),
         filename=JOINT,fmt=0)
    bind(vis+".all_best","installations with two optimal decisions",
         dict(pooled_sites="complete.max"),n,JOINT)
    bind(vis+".all_best","optimal outputs",dict(pooled_hits="hits.max"),pairs,JOINT)
    require(book.get(JOINT,vis+".all_best.hits.max")==book.get(JOINT,vis+".votes_best.hits.max") and
            book.items["joint_sites"]["value"]==1+book.items["collision_one"]["value"],
            "ordered vector scores")
    prefix = "control.marks.attempted"
    bind(prefix+".counts","installations attempted for execution",dict(attempted_control=Q),
         book.get(SELECTION,prefix+".n"),SELECTION)
    require(book.get(SELECTION,prefix+".counts."+Q)==book.get(SELECTION,prefix+".counts."+LIT)
            and book.get(SELECTION,prefix+".n")==book.items["caller_packages"]["value"],"attempts tie")
    for kind in ("full","delete.click"):
        root = "proxy."+kind
        limit = book.get(SELECTION,root+".inputs")
        if kind!="full":
            bind(root,"returning inputs without Click",dict(omit_inputs="inputs"),filename=SELECTION)
            require(book.get(SELECTION,root+".results.switch.matched") ==
                    book.get(SELECTION,root+".results."+LIT+".matched"),"Click concentration")
            bind(root+".results.switch.matched","matching inputs without Click",
                 dict(omit_match="inputs"),limit,SELECTION)
        else:
            bind(root+".results","matching inputs",dict(proxy_keep="keep.matched.inputs",
                 proxy_switch="switch.matched.inputs",proxy_literal=LIT+".matched.inputs"),limit,SELECTION)
    path = "deck."+Q
    bind(path,"distinct ordered deck pairs",dict(string_n="keys"),filename=SELECTION)
    require(book.get(SELECTION,path+".per_key.evidence")=="0","no weighted successes")
    add("string_score",float(Fraction(book.get(SELECTION,path+".per_key.direct"))*100),
        "percent explicit successes",SELECTION+"#"+path+".per_key.direct",fmt=2,
        rule="equal weight per distinct pair of strings")


def transfer(book):
    h = book.sources[HOLDOUT]
    d = h["migration"]
    n = d["n"]
    require(n==d["planned"]==56 and n==8*book.items["working_packages"]["value"],
            "fresh panel must be complete")
    require(d["denominator"]==40*n and d["rates"]["neutral"]==d["rates"]["fixed"]==d["rates"]["mask"],
            "fresh panel design")
    book.bind("dispatch","new invocations",dict(new_calls="received"),h["dispatch"]["planned"],HOLDOUT)
    book.bind("migration","input-directions",dict(new_tests="n",new_normal="normal_returns.n"),n,HOLDOUT)
    book.bind("migration","reference contracts",dict(new_one="only_one",new_both="both",new_neither="neither"),
              2*n,HOLDOUT)
    book.add("new_contracts",2*n,"reference contracts",HOLDOUT+"#migration.n",
             rule="two reference settings for each input and direction")
    book.bind("migration","equally weighted cases",dict(new_cells="denominator"),filename=HOLDOUT,fmt="commas")
    for name,path in (("new_fixed","rates.fixed"),("new_signal","rates.signal"),
                      ("new_reverse","rates.wrong_law"),("new_literal","rates.literal"),
                      ("new_gain","gain"),("new_gain_normal","normal_returns.gain")):
        unit = "percentage points" if "gain" in name else "percent mismatch"
        exact = Fraction(book.get(HOLDOUT,"migration."+path))*100
        book.add(name,float(exact),unit,HOLDOUT+"#migration."+path,
                 fmt=0 if exact.denominator==1 else 2,rule="100 times exact fraction")
    omit = [Fraction(lo) for lo,hi in d["delete"].values() if lo==hi]
    require(len(omit)==7,"complete deletions")
    for fn,which in ((min,"low"),(max,"high")):
        book.add("new_delete_"+which,float(fn(omit)*100),"percentage points",HOLDOUT+"#migration.delete",
                 fmt=2,rule=fn.__name__+" of percentages after omitting each package")


    book.bind("dispatch.status","calls with exceptions",dict(new_errors="error"),
              h["dispatch"]["received"],HOLDOUT)
    codes = ("file","same","setting","both")
    project = book.sources[PROJECTION]
    groups = project["groups"]["migration"]
    share, = {groups[c]["n"] for c in codes}
    require(share*4==n and groups["partial"]["n"]==groups["disjoint"]["n"]==0,
            "all observed result sets overlap and nest")
    book.add("new_quarter",share,"input-directions in each group",PROJECTION+"#groups.migration.*.n",
             n,rule="common count in the four nonempty classes")
    for key,label in (("fixed","new_group_fixed"),("signal","new_group_signal")):
        part = groups["both"]
        book.add(label,100*part["loss"][key]/part["units"],"percent mismatch",
                 PROJECTION+"#groups.migration.both.loss."+key,fmt=0,
                 rule="weighted losses divided by group units")
    require(all(groups[g]["loss"]["signal"]==groups[g]["loss"]["fixed"] for g in codes[:-1]),
            "gain comes from one group")
    require(book.get(RELIABILITY, "counts.responsive")==share and
            book.get(RELIABILITY, "cases.balanced.gain")==d["gain"] and
            book.get(RELIABILITY, "cases.known.best_gain")=="0", "migration sensitivity baseline")
    for key,field,factor,unit,digits in (
            ("other_prior","alternate",100,"percent of hypothetical clients",0),
            ("rare_harm","gain",-100,"percentage points",2)):
        locator = "cases.rare."+field
        amount = factor*Fraction(book.get(RELIABILITY,locator))
        require(amount>0, "harm scenario")
        book.add(key,float(amount),unit,RELIABILITY+"#"+locator,fmt=digits,
                 rule=f"{factor} times the recorded fraction")
    name = "policies."+Q+".same_files"
    check = book.get(PROJECTION,name)
    require(check["pairs"]==check["high_low"]==check["all_three"],"three common files")
    book.bind(name,"orderings of the installed values",dict(new_pairs="pairs",new_same="all_three"),
              check["pairs"],PROJECTION)
    for action,label in ((Q,"new_chosen"),("likely","new_likely")):
        path = "policies."+action+".evidence"
        block = book.get(PROJECTION,path)
        require(block["missing"]==0,"all prompt decisions usable")
        book.add(label,100*block["local"]/(40*block["trials"]),"percent expected local mismatch",
                 PROJECTION+"#"+path+".local",fmt=2,
                 rule="percent of mismatches per trial with four inputs and ten requests")


def composition(book):
    bind, add = book.bind, book.add
    n = book.get(S, "frame.n")
    key = "combined.series.pickrelease_t"
    bind(key, "installations", dict(restricted="n"), filename=R)
    reduced = book.get(R, key+".n")
    bind(key, "installations", dict(restricted_pass="direct"), reduced, filename=R)
    add("restricted_pairs", 2*reduced, "evidence pairs", R+"#"+key+".n", rule="2 * installations")
    bind(key, "evidence pairs", dict(restricted_equal="exact"), 2*reduced, filename=R)
    for key, prefix in (("with_none","null"), ("without_none","plain")):
        root = "strata."+key
        sites = book.get(MENUS, root+".sites")
        bind(root, "installations", {prefix+"_n":"sites"}, n, filename=MENUS)
        bind(root+".direct", "installations", {prefix+"_let":Q+".passed", prefix+"_lit":LIT+".passed"},
             sites, filename=MENUS)
    q = "strata.with_none.direct."+LIT+".targets.null"
    bind(q, "wrong accepted literals", dict(null_wrong="wrong"),
         book.items["wrong_valid"]["value"], filename=MENUS)
    p = "strata.without_none.direct"
    count = 4*book.items["plain_n"]["value"]
    add("plain_total", count, "orders", MENUS+"#strata.without_none.sites", rule="four per installation")
    bind(p, "orders", dict(plain_hits=Q+".hits", plain_values=LIT+".hits"), count, filename=MENUS)
    bind(p+"."+LIT, "installations", dict(plain_complete_loss="errors_per_site.4"),
         book.items["plain_n"]["value"], filename=MENUS)
    require(book.items["null_n"]["value"] + book.items["plain_n"]["value"] == n and
            book.items["null_let"]["value"] + book.items["plain_let"]["value"] == book.items["q_pass"]["value"]
            and book.items["null_lit"]["value"] + book.items["plain_lit"]["value"] ==
            book.items["q_literal"]["value"], "site strata")
    lo,hi = book.get(MENUS, "contrasts."+LIT+".direct.without_none.site.deletion")
    require(Fraction(lo) < 0 < Fraction(hi), "sign sensitivity")
    bind("structured_t.all_four", "percent", dict(group_mean="equal_namespace.estimate",
         group_low="namespace.leave_one_out.0", group_high="namespace.leave_one_out.1"),
         filename=I, fmt=2)
    bind("structured_t.gain.namespace", "percentage points",
         dict(gap_low="leave_one_out.0", gap_high="leave_one_out.1"), filename=I, fmt=2)
    add("preserve_loss", -book.get(I, "structured_t.preserve_change.project.estimate"),
        "percentage points lost", I+"#structured_t.preserve_change.project.estimate", fmt=2,
        rule="negated signed difference")
    bind("structured_t.switch_change.project", "percentage points", dict(change_gain="estimate"),
         filename=I, fmt=2)
    bind("partial.release_c", "installations", dict(partial_n="completed", partial_missing="missing",
        partial_direct="direct.0", partial_upper="direct.1"), n)
    bind("partial.release_c", "switch orders", dict(partial_switch="change.0", partial_cap="change.1"), 2*n)
    add("partial_remaining", 2*book.get(S, "partial.release_c.missing"), "orders",
        S+"#partial.release_c.missing", 2*n, rule="two switch orders per missing installation")
    add("gate_n", (2*n*3+3)//4, "orders", S+"#frame.n", 2*n, rule="ceil(0.75 * 2 * n)")


def previous_studies(book):
    for name,code in (("py","transfer"),("js","js_transfer")):
        q = code+"_t.views."
        g = code+"_g.views."
        count = book.get(CUES, q+"raw_1.units")
        unit = "installed tasks in the earlier "+("Python" if name=="py" else "JavaScript")+" panel"
        book.bind(q+"raw_1",unit,{"cue_"+name+"_n":"units"},filename=CUES)
        for profile,key in ((q, "q"), (g,"g")):
            book.bind(profile+"posterior_1",unit,{"cue_"+name+"_"+key:"optimal"},count,filename=CUES)
            for condition in (["raw_1","count_1"] if name=="py" else ["raw_1"]):
                require(book.get(CUES,profile+condition+".optimal")==0,"prior log outcomes")
            for condition in ("raw_1","posterior_1"):
                require(book.get(CUES,profile+condition+".units")==count,"prior denominator")
            ctrl = book.get(CUES,profile.split(".")[0]+".controls")
            require(any(4*ctrl[side+"_right"] < 3*ctrl[side] for side in ("keep","change")),
                    "prior control failure")


def facts():
    book = Ledger()
    for fill in (population, explicit, evidence, screening, loss_sensitivity, execution, followup, transfer, composition, previous_studies):
        fill(book)
    return book.items
