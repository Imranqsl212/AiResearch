"""Read only. Short, local macOS telemetry log. No actions follow a reading."""
import json
from pathlib import Path
import time
from .guard import Mac, hold, stamp

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2] / ".research-state" / "caller-lab"
    sensor = Mac()
    path = root/("idle-"+stamp().replace(":","-")+".jsonl")
    with path.open("x") as log:
        for i in range(180):
            time.sleep(5)
            s = sensor.sample()
            flags = hold(s)
            log.write(json.dumps(dict(s,hold=flags))+"\n")
            log.flush()
            if not i%24:
                print(s["utc"],s["thermal"],s["pressure"],s["busy_pct"],flags,flush=True)
