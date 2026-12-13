"""Replace local_choice with a lab adapter. Give the service only the prompt string."""
from .factorial import Row, visible, grade, followup
from .trials import digest


def local_choice(text):
    # A stub for demonstrating the wire format, never presented as a model.
    return "KEEP"


def evaluate(row, adapter):
    text=visible(row)
    reply=adapter(text).strip()
    receipt=dict(prompt_sha256=digest(text),status="ok",action=reply)
    if row.branch=="C" and reply=="ASK":
        second=followup(row,reply)
        receipt.update(reply_sha256=digest(second),final=adapter(second).strip())
    if receipt.get("final",reply) not in ("KEEP","SWITCH"):
        receipt["status"]="invalid"
    return dict(receipt=receipt,correct_after_fallback=grade(row,receipt),
                valid=receipt["status"]=="ok")


if __name__=="__main__":
    for t in (0,1):
        print(evaluate(Row("emit","A",0,"current",9,0,0,t),local_choice))
