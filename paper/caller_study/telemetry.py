"""Read only. Short, local macOS telemetry log. No actions follow a reading."""
import argparse
import json
from pathlib import Path
import time
from .guard import Mac, hold, stamp

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--minutes",type=int,choices=range(1,121), default=15)
    duration = parser.parse_args().minutes
    root = Path(__file__).resolve().parents[2] / ".research-state" / "caller-lab"
    sensor = Mac()
    path = root/("idle-"+stamp().replace(":","-")+".jsonl")
    with path.open("x") as log:
        for i in range(12*duration):
            time.sleep(5)
            s = sensor.sample()
            flags = hold(s)
            log.write(json.dumps(dict(s,hold=flags))+"\n")
            log.flush()
            if not i%24:
                print(s["utc"],s["thermal"],s["pressure"],s["busy_pct"],flags,flush=True)
