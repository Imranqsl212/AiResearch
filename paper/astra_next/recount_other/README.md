# Independent recount for three follow-up studies

[Preflight JSON](preflight.json) covers **10,592 planned assignments**. It contains no model outcomes. The verifier uses the Python standard library, hashes frozen source files and imports no study code. It never contacts a service or executes a submitted module.

Run these commands from the repository root with Python 3.10 or newer.

~~~sh
python3 -B -S -m paper.astra_next.recount_other --preflight
python3 -B -S -m unittest paper.astra_next.recount_other.test_choices paper.astra_next.recount_other.test_archives
~~~

Preflight pins each local freeze, checks every request digest and compares prompt multisets and block order across profiles. The displayed code or contracts identify physical file indices. The installed label identifies the start. The diagnostic output identifies the producer. Requested and executed letters give the likelihood. A client confirmation supersedes that likelihood. The verifier checks the resulting assignments against private metadata. Tests use synthetic replies and evaluator records.

## Closed archives

After collection and JS grading, run either the full recount or a selected subset. Repeat `--wave` as needed. JSON goes to stdout unless `--output` names a new file.

~~~sh
python3 -B -S -m paper.astra_next.recount_other --sealed
python3 -B -S -m paper.astra_next.recount_other --sealed --wave crossed_t --wave crossed_g
~~~

Every selected run needs its seal and compressed event archive. Cycle also needs the corresponding sealed panel. JS needs `js_transfer/grades_{profile}.json.gz`. The verifier checks receipt chains, independently reconstructs delivery and matches all eight archived outputs per submitted file against both fixtures before comparing stored grades. It trusts the archived evaluator outputs. Checksums cannot authenticate the original execution. Missing seals or inconsistent records stop the recount. Exit 1 flags collection timing or rotation deviations in the report. Exit 2 signals an audit or input error.

## Reading the counts

* **Crossed** uses 1,024 decisions per evidence presentation. Under `outcomes.views.raw.conflict_active_1_to_9`, divide `net_toward_follow` by `pairs` (256). Invalid pairs contribute zero, with separate bounds for imputing missing actions. Program changes use physical indices. Letter changes use displayed labels. Token deltas run from the first condition to the second. Each control is reused across four rates in comparisons to raw.
* **Cycle** scores 640 new decisions and compares 128 exact copies separately. The four-position ceiling is 28 per context. Repeat dates use Bishkek civil time for both starts and finishes.
* **JS** reports strict and guarded delivery. Only invalid delivery triggers guarded retention. Success uses tenths, with separate earned and possible preservation and repair masses. Contrasts retain signed numerators and common denominators.

**JS layout caveat.** The complementary order factor is which letter appears first. Physical contract order stays the same within all seven package pairs. File 0's contract appears first on six tasks and file 1's on eight. Calling physical order balanced would overstate the design.
