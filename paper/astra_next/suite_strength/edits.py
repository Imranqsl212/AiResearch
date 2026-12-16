"""Fixed, inspectable changes to the two pinned implementations per task."""

import ast
from textwrap import indent


def change(source, original, updated):
    if source.count(original) != 1:
        raise ValueError(f"expected one site for {original!r}")
    return source.replace(original, updated)


def body(source, code, *, prepend=False):
    """Keep imports, signature and docstring, optionally retaining the original body."""
    fn = ast.parse(source).body[-1]
    if not isinstance(fn, ast.FunctionDef) or ast.get_docstring(fn) is None:
        raise ValueError("unexpected reference")
    lines = source.splitlines(True)
    first = fn.body[1].lineno - 1
    return ("".join(lines[:first]) + indent(code + "\n", "    ")
            + ("".join(lines[first:]) if prepend else ""))


def edits(case, record, target):
    """The two controls are outside the five edited implementations per target."""
    uid = case["id"]
    src = case["files"][target]
    shown = case["examples"][0]["outputs"][target]
    variants = {
        "other_reference": case["files"][1 - target],
        "constant_shown": body(src, f"return {shown!r}"),
    }

    def prefix(code):
        return body(src, code, prepend=True)

    def swap(old, new):
        return change(src, old, new)

    if uid == "U01":
        old, new = "([a-zA-Z])([0-9])", "([a-z])([0-9])"
        variants["other_digit_rule"] = swap(new, old) if target else swap(old, new)
        variants["join_digit_capital"] = (
            swap("    snake = re.sub(r'([0-9])([A-Z])', "
                 "lambda m: f'{m.group(1)}_{m.group(2)}', snake)\n", "")
            if target else swap("([a-z0-9])([A-Z])", "([a-z])([A-Z])"))
        variants["trim_padding"] = swap("snake.lower()", "snake.strip('_').lower()")
        variants["split_digit_lower"] = swap(
            "snake.lower()", r"re.sub(r'(?<=[0-9])(?=[a-z])', '_', snake).lower()")
        variants["collapse_underscores"] = swap(
            "snake.lower()", "re.sub('_+', '_', snake).lower()")
    elif uid == "U02":
        period = 'word[-1] == "."' if target else 'word[-1:] == "."'
        variants["other_paragraph_rule"] = (
            swap(r'help.find("\n\n")', "-1") if target
            else prefix(r'help = help.partition("\n\n")[0]'))
        variants["any_period"] = swap(period, '"." in word')
        variants["more_terminators"] = swap(period, 'word.endswith((".", "?", "!"))')
        variants["first_line"] = prefix(r'help = help.partition("\n")[0]')
        variants["continue_ellipsis"] = swap(period, period + ' and not word.endswith("...")')
    else:
        opt = record["option"]
        value = opt["values"][target]
        if uid == "U03":
            # Forcing the lower branch through recursion would never terminate.
            upper = 'title = re.sub(r"(?:^|_)(.)", lambda m: m.group(1).upper(), string)'
            forced = "title" if value else "string[0].lower() + title[1:]"
            variants["force_option"] = body(src, upper + "\nreturn " + forced)
        else:
            variants["force_option"] = prefix(f"{opt['name']} = {value!r}")

    if uid == "U03":
        variants["capitalize_components"] = prefix(
            "string = '_'.join(w.capitalize() for w in string.split('_'))")
        variants["capitalize_suffix"] = prefix(
            "words = string.split('_')\nstring = '_'.join([words[0]] + "
            "[w.capitalize() for w in words[1:]])")
        variants["skip_numeric_prefix"] = prefix(
            r"string = re.sub(r'^([0-9]+)([a-z])', lambda m: m.group(0).upper(), string)")
        variants["word_after_number"] = prefix(
            r"string = re.sub(r'(?<=[0-9])[a-z]', lambda m: m.group(0).upper(), string)")
    elif uid == "U04":
        line = "    it_1, it_2 = tee(it)"
        variants["skip_first_item"] = swap(line, "    it = iter(it)\n    next(it, None)\n" + line)
        for name, method in (("case_insensitive", "lower"), ("trim_items", "strip")):
            variants[name] = prefix(
                f"iterable = (v.{method}() if isinstance(v, str) else v for v in iterable)")
        variants["float_order"] = prefix(
            "iterable = (float(v) if isinstance(v, int) else v for v in iterable)")
    elif uid == "U05":
        variants["numeric_flags"] = change(swap("return True", "return 1"), "return False", "return 0")
        variants["coerce_null"] = swap("if preserve_none and value is None:", "if False:")
        variants["uppercase_short_yes"] = swap(
            "('true', 'yes', 'y', 'on', '1'):", "('true', 'yes', 'on', '1') or value == 'Y':")
        variants["literal_missing"] = swap(
            "value.lower() == 'none'", "value in ('none', 'None')")
    elif uid == "U06":
        variants["no_float_fallback"] = swap("return int(float(value))", "return default")
        variants["float_roundtrip"] = swap("return int(value, base)", "return int(float(int(value, base)))")
        variants["zero_fallback"] = swap("return default", "return 0")
        variants["two_radices"] = prefix("if base not in (10, 16):\n    base = 10")
    elif uid == "U07":
        all_marks = 'PUNCTUATION_REGEX.sub("", s.strip())'
        edge_marks = "s.strip().strip(string.punctuation)"
        variants["trim_twice"] = change(swap(all_marks, all_marks + ".strip()"),
                                        edge_marks, edge_marks + ".strip()")
        variants["unicode_marks"] = swap(all_marks, r're.sub(r"[^\w\s]|_", "", s.strip())')
        variants["keep_backslash"] = swap(
            all_marks, 're.sub("[" + re.escape(string.punctuation.replace(chr(92), "")) '
                       '+ "]", "", s.strip())')
        variants["normalize_newlines"] = prefix(r's = s.replace("\r\n", "\n")')
    elif uid == "U08":
        variants["round_to_even"] = swap("int(c * 255 + 0.5 - FLOAT_ERROR)", "round(c * 255)")
        variants["skip_blue_check"] = swap("hx[0::2] == hx[1::2]", "hx[0:4:2] == hx[1:4:2]")
        variants["rounding_allowance"] = swap("0.5 - FLOAT_ERROR", "0.5 - 0.000001")
        variants["uppercase"] = swap('"%02x"', '"%02X"')
    elif uid == "U09":
        variants["stop_on_miss"] = swap("if save_order:", "if True:")
        variants["ignore_order"] = swap("if save_order:", "if False:")
        variants["trim_tabs"] = swap("string = string.strip(separator)",
                                     r"string = string.strip(separator + '\t')")
        variants["byte_lengths"] = swap("len(truncated) + len(word)",
                                        "len(truncated.encode()) + len(word.encode())")
    elif uid == "U10":
        variants["first_appearance"] = swap("    if not groups:\n        ret",
            "    redundant_order = [k for k in seen if k in redundant_groups]\n"
            "    if not groups:\n        ret")
        variants["only_pairs"] = swap("redundant_groups[k].append(i)", "pass")
        identity = "key_func(i) if key else i"
        variants["text_keys"] = swap(identity, "key_func(i) if key else str(i)")
        variants["integer_keys"] = swap(identity,
            "key_func(i) if key else (int(i) if isinstance(i, float) else i)")
    if len(variants) != 7 or len(set(variants.values()) | {src}) != 8:
        raise ValueError(f"{uid} edit inventory")
    return variants
