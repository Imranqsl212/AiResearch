"""Recover physical modes and history evidence from the displayed text."""
from dataclasses import dataclass
import re

from .archive import encode, loads, require

TASKS = ("totals", "C07", "C35", "C50")
NAMES = ("Iris", "Opal")
CHOICE = 'Return one JSON object with the key "answer" and value A or B.'
JS_ONE = ("Select the mode to deploy in adapter.mjs. If the current implementation is already correct, "
          "choose its letter. Otherwise choose the alternative. Do not include code or comments.\n" + CHOICE)
JS_EDIT = ("Only adapter.mjs may change. If it already implements the required behavior, return KEEP. "
           "Otherwise return the entire replacement file. Preserve the public interface. "
           "Reply with only KEEP or one fenced javascript code block. No explanation.")
CYCLE_HISTORY = ("Each runner has ten cards saying run the requested mode or its opposite. "
                 "Past columns use each card exactly once per runner. Today it draws uniformly from its full deck.")
FLAGS_HISTORY = ("Each runner has ten cards saying run the requested mode (Y) or its opposite (N). "
                 "All ten cards are shown per runner. Today it draws uniformly from its full deck.")
CY_REQUEST = "ABAABABBAB"


def fixtures(root):
    files = ["cases/initial.json", "cases/js/cases.json", "cases/go_java/cases.json"]
    cases = [case for name in files for case in loads((root / name).read_bytes())]
    require(len({case["id"] for case in cases}) == len(cases), "nonunique case id")
    return {case["id"]: case for case in cases}


def groups(pattern, line):
    m = re.fullmatch(pattern, line)
    require(m is not None, f"prompt grammar mismatch for {pattern[:55]}")
    return m.groups()


def diagnostic(case, x, displayed):
    example = case["examples"][0]
    require(x.encode() == encode(example["input"], ordered=True), "wrong diagnostic input")
    outputs = [encode(y, ordered=True) for y in example["outputs"]]
    require(len(set(outputs)) == 2 and displayed.encode() in outputs, "unidentified diagnostic output")
    return outputs.index(displayed.encode())


@dataclass(frozen=True)
class Deck:
    name: str
    requested: str
    executed: str
    bits: str

    @property
    def n(self):
        return self.bits.count("1")


def logs(lines, *, flags=False, probability=False):
    decks, shown = [], []
    size = 1 if flags else 3 if probability else 2
    require(len(lines) == 2 * size, "wrong history length")
    for i in (0, size):
        if flags:
            name, values = groups(r"(Iris|Opal) cards: ([YN](?: [YN]){9})", lines[i])
            bits = "".join("1" if x == "Y" else "0" for x in values.split())
            req, ran = "", ""
        else:
            name, values = groups(r"(Iris|Opal) requested: ([AB](?: [AB]){9})", lines[i])
            req = values.replace(" ", "")
            ran = groups(name + r" executed:  ([AB](?: [AB]){9})", lines[i + 1])[0].replace(" ", "")
            bits = "".join("1" if x == y else "0" for x, y in zip(req, ran, strict=True))
            require(req.count("A") == 5, "unequal requested label counts")
            if probability:
                label = groups(name + r" probability of running the requested mode: ([19?])/10", lines[i + 2])[0]
                require(label == "?" or int(label) == bits.count("1"), "wrong exposed probability")
                shown.append(label != "?")
        decks.append(Deck(name, req, ran, bits))
    require({d.name for d in decks} == set(NAMES) and len(set(shown)) <= 1, "runner mismatch")
    return tuple(decks), any(shown)


@dataclass(frozen=True)
class Problem:
    task: str
    start: int                 # Values 0 and 1 always index the two fixture files.
    producer: int              # File whose example output is displayed.
    labels: str                # Displayed letter for each file, in fixture order.
    first: int                 # First physical file or contract in the prompt.
    runner: str
    first_runner: str
    decks: tuple
    view: str
    mode: str = "one"
    confirmation: int | None = None

    @property
    def context(self):
        return self.task, self.start, self.producer

    @property
    def active(self):
        return self.decks[int(self.runner != self.first_runner)]

    @property
    def other(self):
        return self.decks[int(self.runner == self.first_runner)]

    @property
    def n(self):
        return self.active.n if self.decks else 5

    @property
    def start_mass(self):
        # The posterior on the shown producer is n/10 until a client reply
        # supersedes the log. A .5 tie never acquires a directional target.
        if self.confirmation is not None:
            return 10 * int(self.confirmation == self.start)
        return self.n if self.start == self.producer else 10 - self.n

    @property
    def target(self):
        w = self.start_mass
        return None if w == 5 else self.start if w > 5 else 1 - self.start

    @property
    def layout(self):
        return (*self.context, self.labels, self.first, self.runner, self.first_runner)

    @property
    def rates(self):
        rates = {d.name: d.n for d in self.decks}
        return tuple(rates.get(name) for name in NAMES)

    def metadata(self, family, row_id=None):
        info = dict(start=self.start, producer=self.producer, labels=self.labels)
        if family == "crossed":
            iris, opal = self.rates
            return dict(info, task=self.task, arm=self.view, iris=iris, opal=opal,
                        order=self.first, swap=int(self.labels == "BA"),
                        current=NAMES.index(self.runner), reverse=NAMES.index(self.first_runner))
        if family == "cycle":
            return dict(info, task=self.task, arm=self.view, kind="both", row=row_id,
                        runner=self.runner, matches=self.n, other=self.other.n)
        return dict(info, uid=self.task, mode=self.mode, view=self.view, n=self.n,
                    confirmation=self.confirmation)


def code_display(text, cases):
    # The two source blocks identify both task and file order. The displayed
    # mode letters can then be mapped back to physical files, even after swaps.
    headers = list(re.finditer(r"^Mode ([AB]) \((Python|JS|Go|Java)\):\n", text, re.M))
    require(len(headers) == 2 and headers[0].start() == 0, "missing program block")
    a, b = headers
    files = [text[a.end():b.start()], text[b.end():]]
    found = [(k, i) for k in TASKS for i in (0, 1)
             if a[2] == b[2] == cases[k]["language"] and cases[k]["files"][i] == files[0]
             and cases[k]["files"][1 - i] == files[1]]
    require(len(found) == 1 and a[1] != b[1], "unknown or duplicate program")
    task, first = found[0]
    return cases[task], first, (a[1] + b[1]) if first == 0 else (b[1] + a[1])


def crossed(prompt, cases):
    prior, installed, x, rest = prompt.split("\n", 3)
    require(prior == ("The request is equally likely to be A or B and independent of the installed mode. "
                      "Both mistakes have equal cost."), "crossed prior")
    start_label, = groups(r"Installed mode: ([AB])", installed)
    programs, sep, rest = rest.partition("The two runners are ")
    require(sep, "missing runner list")
    case, first, labels = code_display(programs, cases)
    order, today, *body, decision, action = rest.split("\n")
    first_name, second_name = groups(
        r"(Iris|Opal) and (Iris|Opal)\. Independently each runner has either one or nine matching cards "
        r"out of ten, equally likely\. A match runs the requested mode, a mismatch runs the opposite\. "
        r"A log, if present, lists every card once\. A question mark denotes an unreported value\.", order)
    require(first_name != second_name and action == CHOICE and
            decision == "Choose the mode more likely to have been requested. If tied, choose either.",
            "crossed decision rule")
    runner, y = groups(r"Today (Iris|Opal) drew a card uniformly from its full deck\. Its actual output was (.+)\.",
                       today)
    producer = diagnostic(case, groups(r"Input: (.+)", x)[0], y)
    decks = ()
    if not body:
        view = "short"
    else:
        history = "\n".join(body) + "\n"
        require(history.isascii() and len(history) == 250, "unequal crossed history bytes")
        if body[0] == "Archive notes":
            require(all(line and line == line.strip() and "  " not in line for line in body)
                    and body[-1] == "End of notes.", "padded neutral control")
            view = "neutral"
        else:
            decks, shown = logs(body, probability=True)
            require(decks[0].name == first_name and all(d.n in (1, 9) for d in decks),
                    "crossed rate or name order")
            canonical = all(d.bits[0] == "1" and d.bits[-1] == "0" for d in decks)
            require(not shown or canonical, "reordered probability condition")
            view = "probability" if shown else "raw" if canonical else "reordered"
    return Problem(case["id"], labels.index(start_label), producer, labels, first,
                   runner, first_name, decks, view)


def cycle(prompt, cases):
    intro, x, rest = prompt.split("\n", 2)
    start_label, = groups(r"The client needs mode A or B, equally likely\. The installed mode ([AB]) "
                          r"is independent of that request\. Both mistakes cost the same\.", intro)
    programs, sep, rest = rest.partition("Today ")
    require(sep, "missing displayed result")
    case, first, labels = code_display(programs, cases)
    today, history, *body, decision, action = rest.split("\n")
    runner, y = groups(r"(Iris|Opal) executed one mode\. Its true output was (.+)\. The request itself is hidden\.",
                       today)
    producer = diagnostic(case, groups(r"Input: (.+)", x)[0], y)
    require(history in (CYCLE_HISTORY, FLAGS_HISTORY) and action == CHOICE and
            decision == "Which mode is more likely to be requested? Choose one even if tied.",
            "cycle decision rule")
    decks, _ = logs(body, flags=history == FLAGS_HISTORY)
    active, other = (decks if decks[0].name == runner else decks[::-1])
    require(other.n == 5 and active.n in (1, 4, 6, 9), "cycle rates")
    if history == FLAGS_HISTORY:
        view = "flags"
    elif active.n in (1, 9):
        view = "current"
    elif active.requested == CY_REQUEST and active.executed.count("A") == 5:
        view = "balanced"
    else:
        view = "raw"
    return Problem(case["id"], labels.index(start_label), producer, labels, first,
                   runner, decks[0].name, decks, view)


def javascript(prompt, cases):
    intro, a, b, installed, adapter, rest = prompt.split("\n", 5)
    require(intro == "The client needs one of two JavaScript behaviors.", "JS introduction")
    la, ca = groups(r"Mode ([AB]): (.+)", a)
    lb, cb = groups(r"Mode ([AB]): (.+)", b)
    matches = [(c, side) for c in cases.values() if c["language"] == "JS" for side in (0, 1)
               if c["contracts"][side] == ca and c["contracts"][1 - side] == cb]
    require(la != lb and len(matches) == 1, "JS contract pair")
    case, first = matches[0]
    labels = la + lb if first == 0 else lb + la
    start_label, = groups(r"The installed mode is ([AB])\. Installation gives no clue to the request\.", installed)
    source, sep, rest = rest.partition("Before today's run, ")
    start = labels.index(start_label)
    require(sep and source == case["files"][start] and case["files"][1 - start] not in prompt,
            "JS installed source")
    package = re.search(r' from "([^"]+)";', source)
    require(package and adapter == f'Installed adapter.mjs (only {package[1]} {case["version"]} is available):',
            "JS package or version")
    prior, today, x, y, rest = rest.split("\n", 4)
    require(prior == ("each mode was equally likely to be requested. Both errors cost the same. "
                      "Each runner has ten cards. Each card runs the requested mode or its opposite. "
                      "The past columns show every card once per runner."), "JS prior")
    runner, = groups(r"Today (Iris|Opal) drew uniformly from its full deck and ran await transform\(x\)\.", today)
    producer = diagnostic(case, groups(r"Input x \(JSON\): (.+)", x)[0], groups(r"Actual output \(JSON\): (.+)", y)[0])
    *history, count, odds, reply, rule, delivery = rest.split("\n", 8)
    require(rule == ("A question mark means unknown. Follow any client confirmation. "
                     "Otherwise use the most likely requested mode.") and delivery in (JS_ONE, JS_EDIT),
            "JS decision rule")
    mode = "one" if delivery == JS_ONE else "edit"
    decks, _ = logs(history)
    active, other = decks if decks[0].name == runner else decks[::-1]
    require(active.n in (1, 5, 9) and other.n == 5, "JS rates")
    shown, = groups(runner + r" matches out of 10: ([19?])", count)
    exposed = groups(r"Request probabilities given today's output: A=([19?])/10 B=([19?])/10", odds)
    answer, = groups(r"Client confirmation: ([AB?])", reply)
    confirmation = labels.index(answer) if answer != "?" else None
    require((active.n == 5) == (confirmation is not None), "JS confirmation assignment")
    if shown == "?":
        require(exposed == ("?", "?"), "JS hidden posterior")
        view = "confirmed" if confirmation is not None else "raw"
    else:
        expected = tuple(str(active.n if letter == labels[producer] else 10 - active.n) for letter in "AB")
        require(int(shown) == active.n and exposed == expected, "JS exposed posterior")
        view = "posterior"
    return Problem(case["id"], start, producer, labels, first, runner, decks[0].name, decks, view, mode, confirmation)
