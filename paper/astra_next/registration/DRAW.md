# Draw the sample before collecting answers

This implements the two-stage project and task choices inside each independent pool in the [draft](README.md). It also assigns layouts and generates a schedule of primary requests and confirmations. It does not contact a model. The lab must provide the eligible frame, evidence of linkage and human adjudication, a frozen draw rule and independent random bytes. A successful replay establishes the calculation only.

## Dry run

From this directory use Python 3.11 or newer and the standard library. Use a new output directory each time.

~~~sh
python3 -B -S -m unittest -q test_draw test_decision
python3 -B -S rehearse.py rehearsal
python3 -I -B -S draw.py rehearsal/synthetic.csv
python3 -I -B -S draw.py rehearsal/synthetic.csv --owners 2 \
  --tape rehearsal/tape.bin \
  --frame-sha256 bf14e07a9517c915e657cf2352b85c6a7c2d8759946644c778e346ee8cf1545c \
  --tape-sha256 325818bdebc07054e1a7e269d3a6cbbe85f4b3910a05440c9cc46c0351cdef03 \
  --check rehearsal/out
python3 -I -B -S decision.py rehearsal/out/roster.csv rehearsal/blank.csv \
  --owners 2 --repair-floor-bp 5000 \
  --roster-sha256 382362f0e8d0a11fbf3ebe25d9eeabe125ad000cd149d4ce9cb2690c26eda8c7
~~~

The grade calculator must return a null decision because all 64 assignments are blank. The two synthetic groups, fabricated linkage keys, floor and test bytes are for arithmetic checks only. The routine never writes into an existing output directory. The trial identifiers, custodian data and sampler trace are private research records. Do not include them in model requests.

## The frozen CSV

Use the UTF-8 ASCII subset. Start with the following header. Each identifier is a lowercase letter or digit followed by at most 63 lowercase letters, digits or hyphens. Do not use names, addresses or credentials.

~~~csv
task,account,lineage,links,pool,status,reason,record_sha256
~~~


* Each task and its lowercase SHA-256 digest must be unique. The digest identifies that task's private record including source, review dispositions and exclusions. Record every candidate, including screen failures and earlier development tasks. Freeze the identity map separately.
* Account identifies an owner. Lineage identifies a common project root. Links is an optional space-separated sorted set of additional group keys for shared maintainers, implementation, mirrors and known cross-project relationships. Use one consistent map across all rows. The three namespaces are separate. A declared link connects all rows carrying the same key.
* Status is one of four words. **eligible** requires a pool identifier and complete prior adjudication. **excluded** drops that task alone. **prior** identifies previous exposure and **unresolved** flags uncertainty about linkage. Any component touched by either of the last two is ineligible. Leave the pool empty on every ineligible row. Record a reason code on every row.
* Connected components include paths through excluded items. The smallest account identifier names the component. An eligible row in a blocked component, a component split across pools or fewer nonempty pools than committed will stop the draw. Correct the frame and repeat the review before randomization. The program cannot find omitted links, authenticate evidence behind a digest or certify anyone's independence.

To audit the mechanism against the previously studied corpus in a full checkout, use `python3 -B -S -m paper.astra_next.registration.known` at its root. The [prior-use census](prior.json) marks all 64 existing pairs as prior work, including templates that may lack live outcomes. It finds 29 project roots in 28 source groups from declared public accounts and exact file reuse. More links could merge further groups. Zero pairs enter the sampling frame. This check supplies its own inputs. The draw routine cannot recognize a known task deliberately renamed and omitted from a future register.

## Randomization and probabilities

Freeze the entire frame, linkage rules, design, requested pool count and entropy source before seeing any draws. Arrange independent unbiased bytes with a separate custodian and a precommitted continuation procedure. Keep the byte tape, its digest, the exact frame bytes and their digest. A digest detects change against a trusted commitment. It cannot prove that the tape was random, drawn once or withheld. Do not search for a favorable assignment.

Consume the shortest whole-byte integer covering each required range. For n possible choices accept values below the largest multiple of n within that range, interpreted as an exclusive upper endpoint. Take the remainder modulo n. Reject larger or equal values and continue. Singletons use no bytes. If the tape ends, retain its complete prefix and use only a previously authorized continuation. Audit any change of digest. Never discard a draw.


First take complementary four-bit layout pairs in uniformly shuffled cycles of eight, trimming the last cycle to length. Shuffle all resulting layouts onto sorted pool slots. Before drawing projects, assign two ten-column histories to each slot, one for Iris and one for Opal. For each select the first requested mode fairly, alternate at ranks zero through nine and randomly permute interior ranks 1–8. On a history of n matches the card follows the request exactly for ranks below n. Reuse ranks across views. The other runner stays at five. These are the transfer pilot's nested logs, including its first and last position regularities. They do not exclude partial-reading shortcuts.

Next draw one connected group uniformly within each pool, one eligible lineage uniformly within that group, then one task uniformly within the lineage. Every accepted residue is equally frequent. Independent fresh bytes after each terminating rejection sequence imply independent draws across slots conditional on the assigned layouts. In a pool of G groups, for a group with L eligible lineages and a lineage with T eligible tasks, that task enters with probability 1/(GLT). Each pool contributes one equal-weight contrast. Inverse inclusion probabilities describe the design and are not analysis weights.

Finally randomize primary group order and the four contexts per group. Give each primary context a uniform order of its six presentations under a [balanced design](ORDER.md). The assignment couples orders across groups and depends only on slot labels and layouts. Conditional on these, the fresh tape suffix used to schedule the work is independent of the draws. Condition on the entire presentation schedule in the analysis. After all primary assignments, independently shuffle the confirmation phase with two orders per context. A confirmation always retains its own start and producer and uses five matches. Protecting ordinal positions cannot remove an arbitrary drift shared by owners.

Use the rehearsal's draw command with the locked paths, size and digests. Replace --check with --write for the initial draw only. Retain roster.csv for the [calculator](decision.py), order.csv for the custodian, histories.csv for prompt construction and draw.json for review. The last file includes all input and output digests, the partition, probabilities, byte offsets after layouts and histories, selection and scheduling, and trace rows giving the initial offset, exclusive ending offset, choice count and zero-based index. Have an independent analyst use --check on a fresh copy. The checker rejects changes to any output, including extra files in the designated directory.

## Rendering a prompt from the design

Join the two schedule tables by position only on the trusted construction side. Treat both as private. The two letters of mode_labels tell the builder which label to use for the index-zero and index-one contracts. Show these contracts in mode_order. Print the installed label and matching function. Use the producer index from order.csv to look up the verified example value. Show that value and the active runner name without revealing the producer index. Print the two runner pairs in order, separating letters by spaces. Keep the tally and posterior unknown. A confirmation replaces the final question mark with the specified label.

The files never contain rendered code or answers. The lab must still insert verified source excerpts and the agreed instructions, test paired prompt bytes and tokenizer fit, isolate the evaluation key, freeze every request and check the assembled prompts with independent readers. No file from this directory is itself an input message for a model.
