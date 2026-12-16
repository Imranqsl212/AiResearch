# Independent bridge audit

Run these commands from the repository root with Python 3.10 or later. The checker uses only the standard library. It imports no project code, runs no displayed programs and makes no service calls.

~~~sh
python3 -I -B -S paper/astra_next/bridge_audit/audit.py
python3 -I -B -S -m unittest discover -s paper/astra_next/bridge_audit -v
~~~

The first command reads only the V2 plan and the two frozen bridge rosters. It infers runner roles, log matches and producers from the displayed texts, pairs the four extremes within each context and reconstructs both rosters byte for byte. A pass covers 304 original texts, 76 quartets, 38 histories, six instruments and 3,648 assignments. Zero summaries checked means the audit used no deliveries. The tests use planning data and synthetic responses.

After both profiles have complete archives in `bridge/rosters/bridge_{g,t}/` and the primary analysis has written `bridge/results.json`, run

~~~sh
python3 -I -B -S paper/astra_next/bridge_audit/audit.py --sealed
~~~

This mode checks both seals, event chains and the joint delivery order. It parses each response independently and checks the digest of the absolute choices in trial-ID order. For all 12 profile and instrument combinations it compares overall counts, both paired directions and their contrast. Bounds enumerate all binary completions of invalid endpoints while keeping observed partners fixed. A successful run reports `summaries_checked` equal to 12. It checks neither source-file hashes nor the completion of earlier studies, subgroup analyses or cross-instrument comparisons.
