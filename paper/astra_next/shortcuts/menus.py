"""Replay shared shortcuts and distinguish policy agreement from expected loss."""
from argparse import ArgumentParser
from itertools import combinations
from pathlib import Path
from ..ask_fields import printed
from ..ask_fields import verify as ask
from ..common_bits import verify as bits
from ..record import check,create,dump


def shared():
    tasks=bits.frozen()
    rows=tuple(sorted(w for group in tasks.values() for w in group))
    leave={}
    for uid,group in tasks.items():
        rest=tuple(sorted(w for u,items in tasks.items() if u!=uid for w in items))
        tree=min(bits.exact(rest,3),key=lambda t:(bits.nodes(t),t))
        leave[uid]=bits.score(group,lambda w:bits.predict(tree,w))
    alternate=tuple(2+sum(1<<j for j in x) for k in (0,3,5,8)
                    for x in combinations(range(2,10),k) for _ in range(56 if k in (0,8) else 1))
    result=dict(rows=len(rows),adaptive_examples=list(bits.exact(rows,3)),
                error=dict(zip(("fixed","adaptive"),bits.optimum(rows,0)[:2])),
                expected_loss_tenths=dict(zip(("fixed","adaptive"),bits.optimum(rows,1)[:2])),
                shared=bits.score(rows,bits.three),omissions=leave,
                combined=tuple(map(sum,zip(*leave.values()))),shuffled_weight=len(alternate),
                shuffled_trained=bits.score(alternate,bits.three),shuffled_majority=bits.score(alternate,bits.majority))
    check(result["rows"]==40 and result["shared"]==(0,100) and result["combined"]==(5,110),
          "shared rule")
    return result


def classification():
    views=printed.verify()
    generated=ask.verify()
    recorded=views["per_profile"]
    for k,j in (("fitted","ceilings"),("posterior","posterior"),("ask_gate","ask_gate")):
        check(generated[k]==recorded[j],"generator disagrees with prompt")
    for k,j in (("always_ask","always"),("fixed_guess","fixed"),("hand","hand"),
                ("swap_hand","swap"),("shared_hand","shared"),("batch","batch")):
        check(generated["open"][k]==recorded["open"][j],"Open shortcut")
    return dict(**views,uniform=generated["fresh_gate_and_action"])


def replay(write=False):
    dest=Path(__file__).with_suffix(".json")
    data=dict(transfer=shared(),clarification=classification())
    raw=(dump(data)+"\n").encode()
    if write:
        create(dest,raw)
    check(dest.read_bytes()==raw,"menu comparison changed")
    print("Shared short readers on 40 non-ties and 2,000 prompt checks.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    replay(**vars(parser.parse_args()))
