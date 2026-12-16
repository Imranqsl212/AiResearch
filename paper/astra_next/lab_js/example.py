"""Standalone control. Read only the public display and edit one literal if possible."""
import json
from pathlib import Path
import re
import runpy


def predict(prompt, schema, options):
    start = re.search(r"^The installed mode is ([AB])\.",prompt,re.M)[1]
    goal = re.search(r"^Client confirmation: ([AB?])$",prompt,re.M)[1]
    if goal == "?":
        a, b = re.search(r" A=([19?])/10 B=([19?])/10$",prompt,re.M).groups()
        goal = start if a == "?" else "A" if a > b else "B"
    if schema:
        return json.dumps({"answer":goal}), "stop"
    if start == goal:
        return "KEEP", "stop"
    code = prompt.split("\nInstalled adapter.mjs (only ",1)[1].split("\n",1)[1].split("\nBefore today's run",1)[0]
    matches = list(re.finditer(r":[ \t]+(true|false)(?=[ \t]*[},])",code))
    if len(matches) != 1:
        return "KEEP", "stop"
    m = matches[0]
    value = "false" if m[1] == "true" else "true"
    patched = code[:m.start(1)] + value + code[m.end(1):]
    ticks = chr(96)*3
    return ticks+"javascript\n"+patched+"\n"+ticks, "stop"


if __name__ == "__main__":
    directory = Path(__file__).resolve().parent
    api = runpy.run_path(str(directory/"adapter.py"))
    api["check"](api["public"](directory)[0]["scope"]=="javascript","wrong exercise")
    print(api["collect"](directory,"display-and-toggle-v1",predict))
