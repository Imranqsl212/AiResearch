# What could a veto alone achieve?

Secondary replay of fixed Edit deliveries. Each view has 200 decisions and 1,000 tenths of working and faulty mass each. Masked has 40 decisions and 200 tenths per endpoint. Its rates below are rescaled to 1,000. Each proposal can be kept or released. The oracle knows both test outcomes but never the client's hidden goal.

The target is either the Masked preservation rate or five points more. Public uses only visible probes on both batches and a fixed ordering. If the target cannot be certified it keeps all starts. The ceiling is the greatest possible repair mass at the required preservation under a deterministic veto. An impossible floor means preservation above 100%.

| Profile | View | Target | Masked P / R | Public P / R | Certified | Repair ceiling | New successes needed |
|---|---|---|---:|---:|---:|---:|---:|
| Qwen3 | Raw | Match | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Qwen3 | Raw | +5 pp | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Qwen3 | Count | Match | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Qwen3 | Count | +5 pp | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Qwen3 | Posterior | Match | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Qwen3 | Posterior | +5 pp | 725 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Raw | Match | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Raw | +5 pp | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Count | Match | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Count | +5 pp | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Posterior | Match | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |
| Granite | Posterior | +5 pp | 850 / 0 | 1000 / 0 | Yes | 0 | 0 |

The last column is the fewest additional assignments needing a successful alternative for an oracle to lose strictly less than five points of Masked repair at the stated floor. Zero says only that a veto would suffice with knowledge of the grades. Impossible includes a floor unreachable even with perfect alternative files. See [method and assumptions](README.md) and [exact totals](results.json).
