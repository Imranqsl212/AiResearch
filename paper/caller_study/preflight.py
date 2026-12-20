"""Bench-test the local runtime using unrelated art supplies. No inferential outcomes."""
import argparse
import json
import time

from .guard import check, stamp
from .transport import Guarded, Local, PRIVATE, append, encode, sha


def texts():
    for i, n in enumerate([0, 8, 18, 25]):
        yield (f"Shelf {i}. " + " ".join(f"The box at location {j} has pencils of different colors." for j in range(n))
               + "\nA is red. B is blue. Pick a color for the poster. Reply with one JSON string, A or B.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("families",nargs="+",choices=list("sgq"))
    parser.add_argument("--gpu",type=int,choices=[0],default=0)
    parser.add_argument("--threads",type=int,choices=[1],default=1)
    args=parser.parse_args()
    stamp_id = stamp().replace(":","").replace(".","-")
    cache = PRIVATE / "preflight"
    with Guarded(cache,stamp_id,time.time()+1500) as safety, Local(safety,threads=args.threads,gpu=args.gpu) as runtime:
        for family in args.families:
            profile = runtime.fingerprint(family)
            print(profile["reported"],profile["quant"],profile["version"], flush=True)
            for i,text in enumerate(texts()):
                safety.wait_green()
                b = runtime.payload(profile["reported"], text, "AB", seed=1043+i,temperature=0 if i%2==0 else 0.6)
                runtime.ready(profile)
                start = stamp()
                result = runtime.observe(b,profile)
                row=dict(profile=profile,started=start,ended=stamp(),body=b,result=result)
                append(cache/(stamp_id+".jsonl"),row,True)
                print(family,i,result,flush=True)
                check(json.loads(result["reply"]) in ("A","B") and result["finish"]=="stop","invalid test response")
                safety.rest(max(3,result["ms"]*.0015))
            runtime.evict(profile)
            safety.rest(3)
    print("Test completed",stamp_id)


if __name__=="__main__":
    main()
