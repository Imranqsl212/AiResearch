"""Supplemental observations and attainable limits for fixed Edit messages."""
from fractions import Fraction as F

from ..record import check
from .register import RUN


def field(r):
    paths = [f"response_count/result.json#/transfer_{k}/views" for k in "tg"]
    cells = [v for name in paths for v in r.get(name).values()]
    same = lambda key:sum(c["partition_contexts"][key]["equal"] for c in cells)
    total = sum(c["contexts"] for c in cells)
    # The output counter by itself is equally discriminating on both explicit series.
    check(sum(c["rows"] for c in cells)==1440 and total==400 and same("text_vs_both")==total,
          "metadata changes")
    check(same("text_vs_output")==396 and all(c["partition_contexts"]["text_vs_output"]["equal"]==40
          for path in paths for view,c in r.get(path).items() if view!="count"),"length ties")
    r.add("reply_size",
          f'The number of output tokens alone separated the same replies as the full text in '
          f'{same("text_vs_output")} of {total} groups. Adding both token counts and the finish flag '
          'to the text changed none of the partitions.',
          "Two profiles, five views, 40 contexts and a total of 1,440 Python Edit replies",total,
          "profile, view and context groups",RUN+"response_count.recount",paths,
          "Fitted groups in a fixed pilot. Masked contributes 80 automatic matches. Different token counts need not encode a meaningful distinction.")
    for k,name in (("t","Qwen3"),("g","Granite")):
        path = "client_bit/results.json#/"+k
        z = r.get(path)
        a,b = z["full"],z["tool"]
        for c in (a,b):
            check(c["extra"]==z["kept"]+z["repaired"]-c["unassisted"]
                  ==c["identical_switchable"]*F(c["echo"]),"minimum order probability")
        r.add("order_field_"+k,
              f'An ideal receiver given the {name} Edit text and fixed prompt could match '
              f'{z["kept"]} preservations and {z["repaired"]} repairs if an extra field revealed '
              f'the order with probability {a["echo"]} on tied pairs. Restricting changes to '
              f'{b["switchable"]} contexts increases that minimum probability to {b["echo"]}.',
              "Uniformly drawn explicit Python orders. Full lookup on distinct replies",80,
              "orders",RUN+"client_bit.study",[path,f"mailbox_control/prices.json#/{k}/rows"],
              "Post hoc construction. Same chance of revealing either order. These are expected counts on a fixed distribution with ideal delivery.",
              kind="construction")
