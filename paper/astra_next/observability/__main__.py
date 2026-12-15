"""Decision aid for additional traces after a shared input. No model calls."""
from fractions import Fraction as F
import argparse

from .census import cases
from .rule import menu, miss


def main():
    p = argparse.ArgumentParser(description=__doc__)
    choice = p.add_mutually_exclusive_group(required=True)
    choice.add_argument("--task",help="study pool after one shared non-display call")
    choice.add_argument("--pool",nargs=2,type=int,metavar=("N","D"),
                        help="N inputs remaining including D distinguishing ones")
    p.add_argument("--q",type=F,required=True,help="probability the selected program was requested")
    p.add_argument("--probe",type=F,required=True,help="price per same-program rerun")
    p.add_argument("--identity",type=F,help="price of reading which program ran")
    p.add_argument("--client",type=F,help="price of an exact binding answer")
    args = p.parse_args()
    if args.task:
        corpus = cases()
        if args.task not in corpus:
            p.error("unknown case")
        s,n = corpus[args.task].counts()["ordinary"]
        if not s:
            p.error("the reference pool has no shared return")
        d,n = n-s,n-1
    else:
        n,d = args.pool
    try:
        costs = menu(n,d,args.q,args.probe,label=args.identity,client=args.client)
    except ValueError as e:
        p.error(str(e))
    print(f"After a shared result · {d}/{n} remaining inputs distinguish the two programs")
    print("Equal priors. Same producer throughout. Uniform order without replacement.")
    if d:
        print(f"Mean probes until identification {F(n+1,d+1)}")
        print("Miss probability at each budget")
        for k in range(1,min(5,n)+1):
            print(f"  {k}   {miss(n,d,k)}")
    for method,loss in costs.items():
        marker = "*" if loss==min(costs.values()) else " "
        print(f"{marker} {method:10s}   {str(loss):>10}   ({float(loss):.4f})")
    print("* minimum expected loss, including charges")


if __name__=="__main__":
    main()
