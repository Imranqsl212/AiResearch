# Source-history task and grading lock

On 1 December 2026 (Bishkek), a Codex collaborator selected four distinct public CPython library APIs and wrote fixture expectations before any responses in this study were available to that collaborator. All four contracts were verified against the Python 3.14 documentation. The executable candidates were checked locally with CPython 3.14.7. A human maintainer has not independently reviewed the task selection.

Selection was purposive. Each API exposes two supported settings of one argument, has a small input whose output differs between settings, runs in memory, and admits both agreement and disagreement cases on undisplayed inputs. Each pair of candidates differs only in the supplied argument value. These are new API-mode selection tasks within one language and one standard library. The wrapper programs, inputs, and simulated caller assignments were constructed for the study. Each API genuinely supports both modes. No claim about an actual migration, project defect, or user preference is implied.

| API | Two documented contracts | Diagnostic input | Output under A | Output under B |
| --- | --- | --- | --- | --- |
| [Decimal rounding modes](https://docs.python.org/3.14/library/decimal.html#rounding-modes) | Half to even or half away from zero on a tie | `"2.5"` | `2` | `3` |
| [Text wrapping](https://docs.python.org/3.14/library/textwrap.html#textwrap.TextWrapper.break_long_words) | Break overlong words at width four or keep them intact | `"catalog"` | `["cata", "log"]` | `["catalog"]` |
| [Quartiles](https://docs.python.org/3.14/library/statistics.html#statistics.quantiles) | Use inclusive or exclusive sampling percentiles | `[4, 0, 8, 2, 6]` | `[2.0, 4.0, 6.0]` | `[1.0, 4.0, 7.0]` |
| [ConfigParser.get](https://docs.python.org/3.14/library/configparser.html#configparser.ConfigParser.get) | Interpolate a configuration reference or return its raw text | `{"name": "iris", "label": "%(name)s bins"}` | `"iris bins"` | `"%(name)s bins"` |

Each task has six undisplayed inputs, with separately written expected outputs for each mode. A final candidate passes a target only when its actual outputs pass all six comparisons. The four tasks distinguish the two contracts on three, three, four, and four undisplayed inputs respectively. The displayed input is excluded from grading. Repeated responses to one task reuse its six inputs and do not increase the number of distinct task families.

Run `python3 -m experiments.runner_history_tasks` from the repository root to check that both candidates produce their diagnostic values and pass exactly one of the two hidden suites. The roster freeze should bind the SHA-256 hashes of this document and `experiments/runner_history_tasks.py` before dispatch.
