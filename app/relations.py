"""Parse compound relations without evaluating user text or splitting nested arguments."""

from .parser import CLOSE, InputError, Parser, is_variable, split_relation

COMPARISONS = {"<", ">", "<=", ">=", "!="}
SIGNS = {"<=": r"\le ", ">=": r"\ge ", "!=": r"\ne "}


def separate(ts, marks):
    depth = 0
    pieces = [[]]
    signs = []
    for t in ts:
        if t in CLOSE:
            depth += 1
        if t in CLOSE.values():
            depth -= 1
        if not depth and t in marks:
            signs.append(t)
            pieces.append([])
        else:
            pieces[-1].append(t)
    if depth:
        raise InputError("closeParenthesis")
    return pieces, signs


def ode_calls(ts):
    # In the differential equation only, y and y' abbreviate y(x) and y'(x).
    out = []
    i = 0
    while i < len(ts):
        t = ts[i]
        out.append(t)
        i += 1
        if t == "y":
            while i < len(ts) and ts[i] == "'":
                i += 1
                out.append("'")
            if i == len(ts) or ts[i] != "(":
                out.extend(["(", "x", ")"])
    return out


def compound(ts):
    if not ts:
        return None
    rows, delimiters = separate(ts, {",", ";"})
    ode = any(pair == ("y", "'") for pair in zip(rows[0], rows[0][1:])) and "=" in rows[0]
    if not delimiters and not ode:
        pieces, signs = separate(ts, COMPARISONS)
        if len(signs) < 2:
            return None
        if len({t for t in ts if is_variable(t)}) != 1:
            raise InputError("chainVariable")
        nodes = [Parser(p).parse() for p in pieces]
        return "chain", list(zip(nodes, signs, nodes[1:]))
    if len(rows) > 10:
        raise InputError("relationCount")
    parsed = []
    for row in rows:
        left, op, right = split_relation(row)
        if op != "=":
            raise InputError("systemEquals")

        def side(part):
            if ode:
                return Parser(ode_calls(part), {"y"}).parse()
            return Parser(part).parse()

        parsed.append((side(left), op, side(right)))
    return ("ode" if ode else "system"), parsed


def render_compound(problem, fmt):
    kind, rows = problem
    if kind == "chain":
        return fmt(rows[0][0]) + "".join(SIGNS.get(op, op) + fmt(rhs) for _, op, rhs in rows)
    lines = [fmt(lhs) + "=" + fmt(rhs) for lhs, _, rhs in rows]
    if len(lines) == 1:
        return lines[0]
    return r"\begin{cases}" + r"\\".join(lines) + r"\end{cases}"
