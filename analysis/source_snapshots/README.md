# Archived experiment source snapshot

`checker_timing_pilot_20261124.py` is the exact `experiments/checker_timing_pilot.py` source recorded by the November collection plans (SHA-256 `48f52b1ad3139ecda58a3cc01760550cad4f47873d65a16c1da78cddfd0ccda3`).

The working source later gained bounded timeouts and a read-only `memory_pressure` fallback for managed macOS environments. That operational update is used by the December runner-history collection and is pinned separately there. It does not alter prompts, scoring, or any result from the November studies. The offline verifier selects this snapshot only when a historical plan names the original digest; it verifies the current source for plans that name the later digest.
