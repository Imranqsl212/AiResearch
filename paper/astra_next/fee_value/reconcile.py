"""Compare the analytical calculation to two independent finite-world enumerations."""
import json

from .gate import STAGES
from .study import HERE, OFFERS
from ..record import check


def read(name):
    return json.loads((HERE.parent / name / "results.json").read_bytes())


def reconcile():
    raw = read("fee_value")
    offer = read("fee_audit")
    matched = read("shadow_audit")
    check(raw["scale"] == matched["mass_per_decision"] == 1000 and
          matched["tenths_per_point"] == 10, "units")
    fields = 0
    for p in "tg":
        for arm in OFFERS:
            a = offer[p][arm]
            h = matched["profiles"][p][arm]
            for stage in STAGES:
                first = "perfect" if stage == "selection" else "ticket"
                second = "perfect" if stage == "selection" else "implemented"
                chart = raw["profiles"][p][arm][stage]
                old = chart["results"]["observed"]
                new = chart["results"]["offer"]
                direct = dict(guaranteed=new["floor"], fees_saved=old["fee"] - new["fee"],
                              orders_delta=new["orders"] - old["orders"])
                direct[first + "_saved"] = new["saved"]
                direct[first + "_kept_delta"] = new["kept"] - old["kept"]
                direct[first + "_repaired_delta"] = new["repaired"] - old["repaired"]
                for name, value in direct.items():
                    check(10 * a[name] == value, "offer " + name)
                    fields += 1
                check(a["ask_removed"] + a["log_removed"] == new["changed"], "offer decisions")
                fields += 1
                for ours, theirs in (("observed", "observed"), ("matched", "full"),
                                      ("selective", "selective")):
                    value = chart["results"][ours]
                    panel = h[theirs]
                    other = panel[second]
                    pair = dict(preserved=value["kept"], repaired=value["repaired"],
                                loss_tenths=value["loss"])
                    if ours != "observed":
                        kept = old["kept"] - value["kept"]
                        fixed = old["repaired"] - value["repaired"]
                        pair.update(gross_preserved=kept, gross_repaired=fixed, gross_tenths=kept+fixed,
                                    net_tenths=-value["saved"])
                    check(pair == other, "independent client distribution")
                    check(10 * panel["fees"] == value["fee"] and panel["switches"] == value["orders"]
                          and panel["waived_ask"] + panel["waived_log"] == value["changed"], "waivers")
                    fields += len(pair) + 3
    return fields


if __name__ == "__main__":
    print("Agreement on", reconcile(), "fee and behavior fields")
