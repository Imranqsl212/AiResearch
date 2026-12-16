"""Render paired counts, directions and uncertainty without selecting results by sign."""
from .analysis import comparisons


def label(key):
    method, model = key.split("_")
    return model.upper() + " " + method


def bounds(x):
    return f"[{x[0]:+.2f}, {x[1]:+.2f}]"


def markdown(data):
    full = data["subsets"]["all"]
    n = full["n"]
    profiles = full["profiles"]
    uncertainty = data["uncertainty"]
    lines = [
        "# Does the choice of decoder change the finding?",
        "",
        f"All four complete release rosters cover the same {n} installations in {full['namespaces']} "
        "source namespaces. One project contributes ten replies to each roster. The strict and "
        "recovered rows reuse the same text. Structured rows use a separate generation with "
        "constrained output and a literal lookup. See the [methods](README.md) and "
        "[counts by project](results.json).",
        "",
        " · ".join(f"{key.upper()} `{data['manifests'][key][0]}`" for key in sorted(data["manifests"])),
        "",
        "## Explicit orders",
        "",
        "Both requires success on opposite orders under one labeling. Four requires success under "
        "both labelings. Equal counts identical reply texts across opposite orders. Invalid counts "
        "direct answers that fail to select either value. The control requires at least 75% on each "
        "of Keep and Change. Applying that threshold after recovery is a diagnostic only.",
        "",
        "| Profile | Keep | Change | Both | Four | Equal | Invalid | Control |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for name, row in profiles.items():
        c = row["counts"]
        values = " | ".join(f"{c[k]}/{d*n}" for k, d in (
            ("keep",2), ("change",2), ("both",2), ("all_four",1), ("collision",2), ("direct_invalid",4)))
        lines.append(f"| {label(name)} | {values} | {'pass' if row['passes_75'] else 'fail'} |")
    lines += [
        "",
        "## Physical change and hidden orders",
        "",
        "The two directions count explicit changes by installed release. Only the target default "
        "changes. Reversal requires the optimal value at both rates under both labelings. P and R "
        "give expected preservation and repair. Each difference is Raw minus Masked in percentage "
        "points. The accuracy difference averages the P and R differences.",
        "",
        "| Profile | Older to newer | Newer to older | Reversal | ΔP | ΔR | Δ accuracy |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in profiles.items():
        directions = " | ".join(f"{x['change']}/{x['orders']}" for x in (
            row["directions"]["old_to_new"], row["directions"]["new_to_old"]))
        lines.append(f"| {label(name)} | {directions} | {row['counts']['reversal']}/{n} | "
                     f"{row['preserve_gain_pp']:+.2f} | {row['repair_gain_pp']:+.2f} | {row['gain_pp']:+.2f} |")
    lines += [
        "",
        "## Paired differences",
        "",
        "Gain and loss count projects passing only the first or only the second rule. The net "
        "difference is first minus second in points. Each interval resamples whole source "
        "namespaces while retaining equal project weights. Δ gap is the paired change in the "
        "Raw minus Masked accuracy difference. Recovery can improve masked accuracy too.",
        "",
        "| First minus second | Test | Gain | Loss | Both | Neither | Net [95%] | Δ gap |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for a, b in comparisons(profiles):
        key = a + "-minus-" + b
        d = full["contrasts"][key]
        for criterion, title in (("all_four", "Four"), ("reversal", "Reversal")):
            x = d[criterion]
            ci = bounds(uncertainty[key][criterion]["namespace"]["percentiles"])
            lines.append(f"| {label(a)} − {label(b)} | {title} | {x['gain']} | {x['loss']} | "
                         f"{x['both']} | {x['neither']} | {x['delta_pp']:+.2f} {ci} | "
                         f"{d['gain_delta_pp']:+.2f} |")
    views = data["subsets"]
    titles = {"all":"All", "no_overlap":"New names", "same_layout":"Same layout",
              "singletons":"Singletons", "combined":"All exclusions"}
    headers = " | ".join(f"{titles[key]} ({views[key]['n']})" for key in titles)
    lines += [
        "",
        "## Exclusions",
        "",
        "Each cell shows the number passing Four, the number passing Reversal and the Raw minus "
        "Masked accuracy difference in points. Parentheses give the project denominator. New names "
        "removes four prior package names. Same layout removes changed parameter lists. Singletons "
        "removes all projects from namespaces represented more than once in the original frame. "
        "The last column applies all three restrictions together.",
        "",
        f"| Profile | {headers} |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in profiles:
        cells = []
        for key in titles:
            row = views[key]["profiles"][name]
            c = row["counts"]
            cells.append(f"{c['all_four']} / {c['reversal']} / {row['gain_pp']:+.2f}")
        lines.append(f"| {label(name)} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Namespace weighting and deletion",
        "",
        "Four and Reversal use percentages. Gap uses percentage points. The first estimate weights "
        "projects equally. Brackets show the 2.5th and 97.5th bootstrap percentiles after resampling "
        "namespaces. The deletion range removes one whole namespace at a time. The last column "
        "instead averages the namespace means equally.",
        "",
        "| Profile | Measure | Project mean [95%] | Delete one namespace | Equal namespace mean |",
        "|---|---|---:|---:|---:|",
    ]
    for name in profiles:
        for key, title in (("all_four", "Four"), ("reversal", "Reversal"), ("gain", "Gap")):
            u = uncertainty[name][key]
            x = u["namespace"]
            lines.append(f"| {label(name)} | {title} | {x['estimate']:.2f} {bounds(x['percentiles'])} | "
                         f"{bounds(x['leave_one_out'])} | {u['equal_namespace']['estimate']:.2f} |")
    lines += [
        "",
        f"Each interval uses {data['draws']:,} paired resamples with seed {data['seed']}. A zero-width "
        "range can follow from an invariant observed outcome. The intervals describe sensitivity to "
        "the observed sample. Shared maintainers, dependencies and training exposure may cross namespace "
        "boundaries. The exclusions also change the mix of tasks. None of these checks establishes "
        "population coverage, a causal effect of response syntax or successful repair of a library.",
    ]
    return "\n".join(lines) + "\n"
