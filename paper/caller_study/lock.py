"""Lock or verify the design independently of any outcome records."""
import argparse
import json
from paper.astra_tse.holdout.plan import expected
from .design import HERE, OLD, PLAN, INSTALL, summary
from .guard import check
from .transport import ENGINE_SHA, MANIFESTS, WEIGHTS, encode, file_hash, sha

LOCK = HERE/"lock.json"
SOURCES = (
    "PROTOCOL.md","design.py","endpoints.py","operations.py","one_call.py","audit/check.py",
    "audit/README.ru.md","audit/packet.py","audit/check-calculation.zip",
    "../astra_tse/future/schedule.py","../astra_tse/future/frame.json","../astra_tse/future/reader.py",
    "../astra_tse/future/grade.py","../astra_tse/future/outcomes.json",
    "../astra_tse/holdout/design.json","../astra_tse/holdout/plan.py","../astra_tse/holdout/calibration.json",
    "../astra_tse/replay/worker.py","../astra_tse/replay/collect.py","../astra_tse/results/holdout_calls.csv",
    "../astra_tse/results/installations.csv","../astra_next/binding/runs/pickrelease_t/plan.jsonl.gz",
)


def hashes():
    return {name:file_hash(HERE/name) for name in SOURCES}


def configuration():
    caller,_,rows = expected()
    return dict(protocol="paired-caller-1",base_commit="8b1358ec0385cbb4c14917580d6ef56a5a478e24",
                assignment=summary(),underlying=hashes(),models=WEIGHTS,manifests=MANIFESTS,
                engine=ENGINE_SHA,caller_python=caller["python"],new_package_calls=len(rows),
                package_addresses=sha(encode(rows)),new_standard_calls=192)


def verify(complete=False):
    config = json.loads(LOCK.read_bytes())
    check(config["underlying"]==hashes(),"input drift")
    check(config["models"]==WEIGHTS and config["manifests"]==MANIFESTS and
          config["engine"]==ENGINE_SHA,"profile drift")
    if complete:
        check(config==configuration(),"design drift")
    return file_hash(LOCK)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true")
    if parser.parse_args().freeze:
        check(not LOCK.exists(),"already locked")
        body = json.dumps(configuration(),sort_keys=True,indent=2)+"\n"
        with LOCK.open("x",encoding="utf-8") as out:
            out.write(body)
    print("verified",verify(True))
