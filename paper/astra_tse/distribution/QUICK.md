# Read the two letter experiments

Use Python 3.11 or later with its standard library. These commands read the ZIP
in place. No installation, network, local model, repository or account is needed.

```sh
python3 -I -B -S headline.zip
python3 -I -B -S headline.zip --site click --prompts
python3 -I -B -S headline.zip --site R027 --json
python3 -I -B -S headline.zip --json
```

The ZIP is also an ordinary archive. You can extract it and inspect the complete
program in `__main__.py` before running it. In the extracted directory the alternative
command is `python3 -I -B -S __main__.py`. SHA256SUMS covers all the other files
in the archive. The ZIP has a fixed technical timestamp. The original freeze and
collection dates are inside the records.

## What to look for

* Each model has ten calls per installation. Keep, change, high, low and mask
  occur under two labelings in shuffled order. The sixty-first listed package
  lies outside the fixed cap. This reader uses only the first sixty.
* The first table compares opposite orders or visible decks while keeping the
  labeling fixed. Hits counts optimal choices, Both counts pairs with two hits,
  Opposite counts pairs with no hit and Same counts pairs with an identical answer.
  Pass requires all four decisions on one installation to be optimal.
* Possible gives an upper limit on Pass for a lookup fitted separately at each
  installation and assignment. It sees the reply and the fields shared between
  the two prompts. Mean is expected agreement with the request. Best mean is
  the highest attainable under that same lookup. The lookup cannot read the
  varying ticket, deck, token count, timing or position.
* The second table compares the two labelings of a fixed order or deck. Retained
  means both replies chose the same physical default. The fractions optimal among
  retained choices have no value when no comparison was retained.
* The third table uses both replies to a single condition together. It orders
  them by putting the menu in which A denotes the display first. The program
  tries each of 16 binary rules on AA, AB, BA and BB. The site columns optimize
  separately at each installation. The shared columns optimize over one rule
  for all sites. Each maximum is taken separately. This task has two outputs
  per installation. The JSON field `together` includes every rule, with D for
  the displayed binding and O for the opposite one. The lookup scores are
  descriptive upper limits fitted to the same data used to measure them.
* The last table matches orders and decks that favor the same action. Display
  is the letter referring to the observation. Target is the common optimal
  letter. The four rows per model use the same sixty cases.
* Use a package name or its R001 to R060 code to see the trial identifiers,
  menus, responses and physical selections in collection order. On a masked
  prompt either value has the same expected score. In the site JSON, weights
  give the conditional mass on A and B in tenths. A Python literal is shown
  as text, so the expression None and a missing target have distinct encodings.

## Scope and provenance

The original experiment recorded two complete 600-prompt letter series. The
reader checks pinned record digests, chain order, prompt and answer hashes, the
two protocol documents and model manifests. It derives targets from the text
by enumerating the two requests and ten possible card positions. It reads no
stored score or inferred target. The records contain normalized declaration
signatures, fixed package identifiers and archive locators. They contain no
upstream packages or model weights. Upstream names and metadata remain
attributable to the projects indicated in the release list.

The checks detect changes relative to the pinned records. They do not certify
the historical collection process or authenticate the person who supplied an
archive. The larger companion covers literal replies, the interrupted series,
resampling, caller observations and the journal copies. This reader was prepared
with knowledge of the study results.
