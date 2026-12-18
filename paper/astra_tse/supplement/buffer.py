"""Why a test can still pass after a serialization change."""
from .model import Page, RAW, LABELS, require, result, tab
from .usage import SECTION


def page():
    summary = result("buffer")
    data = tab("buffer")
    checks = tab("buffer_checks")
    selected = tab("buffer_choices")
    require(summary["usable"]==len(data)==72 and not summary["format_disagreements"],"buffer calls")
    p = Page("buffer",SECTION,"When both sides use the same default",
        "In both msgpack distributions, test_get_buffer compares a buffered result with "
        "packb on the list [1, 2]. Both sides specify True. We adapted this comparison "
        "to ask when it could detect a change in the default.",
        ["witness/protocol.md","witness/design.json","witness/calls.jsonl.gz",
         "results/buffer.csv","results/buffer_checks.csv","results/buffer_choices.csv"])
    p.p("We verified the syntax of the test in both releases and reconstructed the two "
        "operands separately using the Python implementation. We fixed the variants locally "
        "after examining the tests and earlier results. Each of two releases contributed "
        "two files, three lists, two operands and three argument choices. All "
        f'{len(data)} fresh interpreters reached the expected constructor with the intended value.')
    groups = ("integer","text","bytes")
    rows = []
    for label,x in zip(("2 (original)",'"2" (text)','b"2" (bytes)'),groups,strict=True):
        row = [label]
        for mode in ("False","True"):
            values = [r["observed"] for r in data if r["input"]==x and
                      (r["argument"] if r["argument"]!="omit" else r["default"])==mode]
            require(len(values)==12 and len(set(values))==1,"constant by effective value")
            row.append(bytes.fromhex(values[0]).hex(" "))
        rows.append(row)
    p.table("Bytes produced for a list beginning with the integer 1",
            ["Second element","Effective False","Effective True"],rows,[182,167,167],
            note="Each cell represents 12 invocations. The original list comes from the "
                 "distributed test. We supplied the two variations.")
    rows = []
    for a,b in (("True","True"),("omit","True"),("omit","False"),("omit","omit")):
        item = [a,b]
        for x in groups:
            vals = [r["detects"] for r in checks if r["buffer"]==a and r["packb"]==b and r["input"]==x]
            require(len(vals)==2 and "" not in vals,"release coverage")
            item.append(sum(map(int,vals)))
        rows.append(item)
    p.table("Releases in which editing the declaration changes the test verdict",
        ["Buffer","packb","Integer","Text","Bytes"],rows,[111,111,98,98,98],left=2,density="compact",
        note="Out of two per cell. On the byte list, a fixed True reference accepts only "
             "the edited old file and the unedited new file. False reverses the verdicts. "
             "With both arguments omitted, the expected bytes change with the file.")
    rows = []
    for s in RAW:
        items = [x for x in selected if x["series"]==s and x["task"]=="evidence"]
        available = [x for x in items if x["file"]]
        require(len(items)==4,"four deck decisions")
        rows.append([LABELS[s],len(available)]+
                    [sum(int(x[k]) for x in available) if available else "—"
                     for k in ("integers","bytes","shared")])
    p.table("Files selected on four visible decks per series",
        ["Series","Valid","Integer","Bytes, fixed","Bytes, shared"],rows,
        [128,62,82,116,128],density="compact",
        note="Pass counts among usable choices on the assigned new base. Omit the buffer "
             "argument. Set the reference to the more likely value or let it share the default. "
             "These replies predate this exercise. No model saw either operand.")
    p.note("One example selected after inspection. The upstream comparison checks a buffer. "
           "Its authors need not have intended to test a default.")
    return p
