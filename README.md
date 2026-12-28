# When both files pass the same test

How do language models choose a Python default when a recorded example may be misleading? In **21 of 30 libraries**, a separate check accepted both files even though they behaved differently on other inputs.

[**Read the manuscript**](paper/xq6eu_tse/output/pdf/manuscript.pdf) · [**Technical appendix**](paper/xq6eu_tse/output/pdf/appendix.pdf) · [**Interactive walkthrough**](site/README.md) · [**Data and verification**](reproduction/artifact/README.md)

### Registered comparison · XQ6EU

**H1 was not supported.** Stating how reliably the example reflected the simulated request raised expected mismatch from **34.17% to 34.92%**. Hidden minus stated was **−0.75 percentage points** (paired project bootstrap 95% interval −1.3125 to −0.1944). Disclosure helped on 7 projects, hurt on 14 and tied on 9.

![Hidden minus stated mismatch and 95% project intervals. OLMo and Rnj have negative point estimates, Gemma positive. Only the equal-weight panel is primary.](site/primary.svg)

Each response selected one of two files. We compared its behavior with explicit reference calls on eight withheld inputs. The 6,228 replies include 1,440 controls. Projects and the three implemented profiles have equal weights. **Rnj** needed a loader adjustment and failed one copying control (81/120, minimum 90). Its weight remains one third. The interval describes this panel of projects and configurations.

[Registration](https://doi.org/10.17605/OSF.IO/XQ6EU) · [Transparent Changes](paper/xq6eu_tse/TRANSPARENT_CHANGES.md) · [Results table](paper/xq6eu_tse/results/contrasts.csv)

### Exploratory analysis · from a prompt to a program

With **the same two probabilities** in opposite orders, OLMo chose different TOML writers. Both passed on a short string. One preserved a carriage return on readback, the other dropped it. [Trace the two replies and executions](paper/xq6eu_tse/DISPATCH.md).

![Post hoc comparison of expected mismatch by probability order. On the panel, 28.30% with the larger value first and 33.49% with the smaller first.](site/order.svg)

![Of 271 file switches, 191 escaped the check. Of 1,467 changed results, 977 came from those switches.](site/behavior.svg)

In [five document libraries](paper/xq6eu_tse/results/reader_effects.csv), 324 of 1,728 paired calls produced different text. Only 23 differed after parsing. These counts reuse inputs. For maintenance, test an input that distinguishes the implementations and specify which differences the caller must preserve. [Limits of the order comparison](paper/xq6eu_tse/DISPLAY_ORDER.md) · [Downstream checks](paper/xq6eu_tse/OBSERVERS.md)

### Reproduce the main result

From a checkout with Node.js installed, run one command. It checks the archived responses and recomputes the estimate and interval offline, with no model or package installation.

```sh
node reproduction/xq6eu_replay.mjs
```

[Full reproduction guide](paper/xq6eu_tse/REPRODUCE.md) · [Evidence index and previous studies](RESEARCH_GUIDE.md) · [Author review and AI disclosure](paper/xq6eu_tse/AUTHOR_REVIEW.md) · [Prospective order study, unfiled](author_review/order_validation/README.md)

**Author-review draft.** The manuscript is titled *Choosing Python Defaults from Noisy Examples with Language Models*. The archived article, exploratory analyses and proposed follow-ups have separate scopes. No external reproduction is claimed.
