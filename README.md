# When Should a Model Put the Bug Back?

When should a truthful execution change working code? On four CPython APIs, three selected model settings showed a 98.7 to 100 percentage-point contrast in following the producer when we held the display fixed. The fourth showed -1.3. This retrospective comparison covers **76 matched sets from 38 histories per setting**. A lookup using just three log columns attains +100 without reading either program. Safer independent editing remains an open question.

![The same execution can support keeping or switching under different selection histories](paper/astra/figures/decision.png)

Imran Zakirov, Nuriya Iosifova, Anna Kramich

[Revised paper](paper/astra/manuscript.pdf) · [Supplement](paper/astra/supplement.pdf) · [Author packet](paper/astra/dist/authors.zip) · [Anonymous packet](paper/astra/dist/anonymous.zip) · [Interactive demo](paper/astra/demo/index.html)

From the repository root or a freshly extracted packet, run the standard-library check with Python 3.12 or 3.14.

```sh
python3 -B -S -m paper.astra.replay
```

## Research artifacts

- [Rebuild instructions](paper/astra/README-local.md) and [claim index](paper/astra/claims.json)
- [Changes after independent recount](paper/astra/discrepancies.md) and [historical test evidence](paper/astra/history/README.md)
- [Exploratory local pilot](paper/astra/lab/pilot.md), [lab tools](paper/astra/lab/README.md), [design and power](paper/astra/design/PREREGISTRATION.md) and [candidate registry](paper/astra/corpus/README.md)
- [Related work](paper/astra/related/README.md), [venue comparison](paper/astra/related/venues.md), [internal AI reviews](paper/astra/review/README.md) and [author materials](paper/astra/communication/README.md)
- [Six-slide talk](paper/astra/talk/astra.pptx) and [developer note](paper/astra/communication/developer.pdf)

## Historical edition

The [December 9 manuscript](submission/when-should-a-model-put-the-bug-back.pdf) and [c5 verifier](paper/c5/README.md) retain their original numbering and data bindings at commit `ca29be66cf3802ceb87cb189f480e16bf27c57e9`. Earlier agent-stopping, retrieval and other project records do not contribute to the new denominators. No release or submission is implied by this local revision.
