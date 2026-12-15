"""Compact English report for the fixed JSON analysis."""

NAMES = {
    "low": "Low spread",
    "central": "Central",
    "positive": "Positive correlation",
    "high": "High spread",
    "skew": "Rare losses",
    "rate_flips": "Separate flips",
    "nested_flips": "Nested flips",
    "two_layouts_25": "Two layouts, .25",
    "two_layouts_80": "Two layouts, .80",
    "two_projects_50": "Two lineages, .50",
    "pilot_stress": "Pilot stress",
    "pilot_centered": "Centered pilot",
}


def _table(lines, headers, rows):
    def add(cells):
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    add(headers)
    add(["---"]*len(headers))
    for row in rows:
        add(row)
    lines.append("")


def _rate(cell):
    return f'{cell["rate"]:.3f}'


def _pair(xs, factor=1):
    return " / ".join("—" if x is None else f"{x*factor:.2f}" for x in xs)


def _first(laws, sizes, case="target", metric="joint"):
    if any("unavailable" in model for model in laws):
        return "—"
    for n in sizes:
        if all(model["sizes"][str(n)]["cases"][case][metric]["wilson95"][0] >= .80
               for model in laws):
            return n
    return "—"


def markdown(result, digest):
    info = result["pilot"]
    sims = result["simulations"]
    sizes = result["independent_organizations"]
    grids = result["resources"]["grids"]
    single = [model for model in sims.values() if model["cost_key"] == "1x1"]
    available = [name for name, model in sims.items() if "sizes" in model]
    focus = [k for k in ("central", "high", "skew", "pilot_stress", "pilot_centered") if k in available]
    selected = [str(n) for n in sizes if n in (48, 96, 144, 288, 384, 480)]
    examples = [str(n) for n in sizes if n in (48, 144, 384)]
    lines = ["# Planning with a closed pilot" if info else "# Synthetic planning reference", "",
             "All rejection rates concern simulated future studies. Each study uses new organizations. "
             "See `paper/astra_next/planning/README.md` for the estimand, assumptions and limits.", "",
             f'Each scenario uses {result["replicates"]:,} studies per size. '
             "Pairs show preservation followed by repair. All spreads and half-widths are percentage points.", ""]
    if info:
        full = info["one_per_organization"]
        levels = info["pilot_project_means"]
        leaves = info["omit_one_organization"].values()
        ranges = [f'{100*min(m["sd"][j] for m in leaves):.2f}–{100*max(m["sd"][j] for m in leaves):.2f}'
                  for j in (0, 1)]
        lines += [f'Pilot summary SHA-256 `{info["sha256"]}`.', "",
                  f'Ten lineages in nine organizations supplied {info["distinct_pairs"]} distinct pairs. '
                  f'The one-project-per-organization SDs are {_pair(full["sd"], 100)}. '
                  f'Omitting each owner in turn gives SD ranges of {" / ".join(ranges)}. '
                  f'The stressed SDs are {_pair(info["stress_sd"], 100)}. '
                  "The two release changes and eight option changes enter the same nuisance pool.", "",
                  f'Pilot project averages in percent were {_pair(levels["raw"], 100)} for raw and '
                  f'{_pair(levels["masked"], 100)} for masked. The planning effects remain fixed.', ""]
        for msg in info["warnings"]:
            lines.extend(["**Caution**  " + msg, ""])
    lines += ["## Planning point and precision", "",
              "The planning alternative improves preservation by five points with unchanged repair. The test concerns positive preservation gain. This screen does not require the observed gain to reach five points or a lower bound to exceed five. "
              "A screen passes at the first listed size with a lower 95% Wilson limit of at least .80 "
              "for simulated joint power. The product column requires both t tests and both bounded products. "
              "The strict columns change the repair margin to 2.5 points. "
              "A dash indicates no crossing or an unavailable model.", ""]
    rows = []
    for k, model in sims.items():
        corr = model["organization"]["correlation"]
        rows.append([NAMES[k], _pair(model["organization"]["sd"], 100),
                     "—" if corr is None else f"{corr:.2f}",
                     *(_first([model], sizes, case, metric) for case in ("target", "strict")
                       for metric in ("joint", "joint_with_product_guard"))])
    rows.append(["All single-grid scenarios", "", "",
                 *(_first(single, sizes, case, metric) for case in ("target", "strict")
                   for metric in ("joint", "joint_with_product_guard"))])
    _table(lines, ["Scenario", "SDs by organization", "Correlation", "t, J", "t + product, J",
                   "Strict t, J", "Strict t + product, J"], rows)
    for k, model in sims.items():
        if "unavailable" in model:
            lines.extend([f'{NAMES[k]} omitted. {model["unavailable"]}.', ""])
    lines += ["J counts independent organizations. Single-grid scenarios use one project and one layout per organization. "
              "These screens describe power under listed distributions. Check false positives separately "
              "before interpreting any crossing.", ""]
    rows = []
    for k in focus:
        for n in selected:
            cell = sims[k]["sizes"][n]
            case = cell["cases"]["target"]
            ci = case["joint"]["wilson95"]
            rows.append([NAMES[k], n, _rate(case["joint"]), f'{ci[0]:.3f}–{ci[1]:.3f}',
                         _rate(case["joint_point_5pp"]), _rate(case["joint_with_product_guard"]),
                         _pair(h["mean_pp"] for h in cell["halfwidth"]),
                         _pair(h["p90_pp"] for h in cell["halfwidth"])])
    _table(lines, ["Scenario", "J", "Joint t", "MC 95%", "Also estimate ≥5", "t + product",
                   "Mean half-width", "90th percentile"], rows)
    lines += ["## Alternative effects", "",
              "Each column gives joint t power. Its heading gives the two true changes in points. "
              "The last column uses a 2.5-point repair margin. All others use five points.", ""]
    cases = ("small", "target", "large", "repair_down", "repair_up", "adverse_shift", "strict")
    _table(lines, ["Scenario", "J", "+2 / 0", "+5 / 0", "+8 / 0", "+5 / −2", "+5 / +3", "+3 / −2", "+5 / 0 strict"],
           ([NAMES[k], n, *(_rate(sims[k]["sizes"][n]["cases"][c]["joint"]) for c in cases)]
            for k in focus for n in examples))
    lines += ["## False positives", "",
              "At each single boundary the other effect has five points of clearance. "
              "The component rate also bounds the joint rate along that face of the location model. "
              "The double boundary sets both gaps to zero. Product shows the larger of the two "
              "single-boundary joint rates after adding the guard. The nominal level is .025. "
              "A displayed zero can reflect rounding. At .025 the Monte Carlo standard error is .0011.", ""]
    rows = []
    for k in focus:
        for n in selected:
            cases = sims[k]["sizes"][n]["cases"]
            a, b = cases["null_preservation"], cases["null_repair"]
            prod = max(rec["joint_with_product_guard"]["rate"] for rec in (a, b))
            rows.append([NAMES[k], n, _rate(a["preservation"]), _rate(a["joint"]), _rate(b["repair"]),
                         _rate(b["joint"]), _rate(cases["null_both"]["joint"]), f"{prod:.3f}"])
    _table(lines, ["Scenario", "J", "P component", "P joint", "R component", "R joint", "Both joint", "Product"], rows)
    lines += ["## Dependence among the five raw histories", "",
              "Each matched context still has one masked call. Conditional on project susceptibility, "
              "a separate flip can reverse that choice at each rate. A nested flip acts on all five rates "
              "together. Both scenarios have the same marginal switch probability.", ""]
    _table(lines, ["J", "Separate joint t", "Nested joint t", "Separate t + product", "Nested t + product"],
           ([n, *(_rate(sims[k]["sizes"][n]["cases"]["target"][m])
                  for m in ("joint", "joint_with_product_guard") for k in ("rate_flips", "nested_flips"))]
            for n in selected))
    lines += ["## Equal numbers of edit calls", "",
              "The central scenario uses independent projects. Repeats use two layouts on the same project. "
              "Overlap uses two different lineages under the same owner. Values are joint t power.", ""]
    rows = []
    for n in (48, 96, 144, 288, 384):
        if n in sizes and n//2 in sizes:
            vec = [_rate(sims[k]["sizes"][str(j)]["cases"]["target"]["joint"]) for k, j in (
                ("central", n), ("two_layouts_25", n//2), ("two_layouts_80", n//2), ("two_projects_50", n//2))]
            rows.append([24*n, n, n//2, *vec])
    _table(lines, ["Calls", "Independent J", "Paired J", "Independent", "Repeat .25", "Repeat .80", "Overlap .50"], rows)
    lines += ["## Resources for one primary model", "",
              "Each project receives 24 edit calls. Hours assume serial generation including a per-call overhead. "
              "The cap scenario assumes every answer reaches 1,152 tokens at 12 tokens per second and a four-second overhead. "
              "All durations exclude grading and case construction.", ""]
    headers = ["Projects", "Calls", "Generated cap", "Fast hours", "Slow hours", "Cap hours"]
    if info:
        headers.append("Pilot pace hours")
    rows = []
    for n in sizes:
        data = grids["1x1"][str(n)]
        row = [n, f'{data["edit_calls"]:,}', f'{data["max_generated_tokens"]:,}',
               *(f'{v:.1f}' for v in data["serial_hours"])]
        if info:
            row.append(f'{data["pilot_projected_hours"]:.1f}')
        rows.append(row)
    _table(lines, headers, rows)
    lines += ["The next table uses the largest listed independent design within each illustrative window "
              "at 29 seconds per edit. Power refers to the five-point target with unchanged repair. "
              "Here each pair gives the joint t rate followed by the rate with the product requirement.", ""]
    rows = []
    for h in result["resources"]["hours"]:
        n = max((s for s in sizes if grids["1x1"][str(s)]["serial_hours"][1] <= h), default=None)
        if n:
            rows.append([h, n, *(" / ".join(_rate(sims[k]["sizes"][str(n)]["cases"]["target"][m])
                                            for m in ("joint", "joint_with_product_guard")) for k in focus)])
    _table(lines, ["Hours", "J", *(NAMES[k] for k in focus)], rows)
    lines += [f'Full JSON SHA-256 `{digest}`.', ""]
    return "\n".join(lines)
