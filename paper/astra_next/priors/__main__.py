"""Read-only design check. It never opens a run directory."""

from .design import plan
from ..profiles import PROFILES


if __name__ == "__main__":
    for profile in PROFILES:
        rows = plan(profile)
        print(profile, len(rows), "candidate choices,",
              max(len(r["prompt"].encode()) for r in rows), "maximum prompt bytes,",
              sum(r["options"]["num_predict"] for r in rows), "maximum generated tokens")
