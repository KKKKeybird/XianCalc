"""Convert bounded, conventional plain-text queries to editable LaTeX.

Use the calculator's own parser. Preview and execution must agree.
No SymPy evaluation takes place while the user is typing.
"""

import re

from .brackets import translate
from .messages import present
from .parser import ALIASES, GREEK, InputError, Parser, is_variable, split_relation, tokens
from .relations import compound, render_compound


def normalize(source):
    if not isinstance(source, str) or not 0 < len(source) <= 1024:
        raise InputError("inputLength")
    text = source.strip().strip("$").translate(str.maketrans("（）［］，；＝：", "()[],;=:"))
    text = re.sub(r"\s+", " ", text)
    text = re.sub(
        r"^nsolve\(([^,=]+)=([^,=]+),\s*([a-zA-Z]),(.+)\)$", r"nsolve((\1)-(\2),\3,\4)", text
    )
    text = re.sub(r"^gamma\(", "Gamma(", text)
    if text.count("=") > 1:
        text = re.sub(r"\s+and\s+|，|且", ",", text, flags=re.I)
    text = re.sub(r"(?<!\\)\b(?:infinity|infty|inf)\b|无穷大|无穷", "oo", text, flags=re.I)
    text = re.sub(r"(?<![\w.])(\d+(?:\.\d*)?)[Ee]([+-]?\d+)\b", r"(\1*10^(\2))", text)
    text = text.replace("**", "^").replace("＋", "+").replace("－", "-").replace("π", "pi")
    text = re.sub(
        r"^(?:解方程组|求解方程组|解微分方程|solve system(?: of equations)?\s+|solve ode\s+)\s*",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(r"^(?:求解方程|解方程|solve\s+)(?=.+[=<>≤≥≠])", "", text, flags=re.I).strip()
    text = re.sub(r"^solve\(([^,=]+)=([^,=]+),\s*([a-zA-Z])\)$", r"solve((\1)-(\2),\3)", text)
    text = translate(text)
    solve_for = re.fullmatch(r"([^=<>]+)=([^=<>]+) for ([a-z])", text, re.I)
    if solve_for:
        return f"solve(({solve_for[1]})-({solve_for[2]}),{solve_for[3]})"
    if re.fullmatch(r"d/d[a-z]", text, re.I):
        raise InputError("derivativeBody")
    taylor = re.fullmatch(
        r"taylor(?: series)?(?: of)?\s+(.+?)\s+(?:at|around)\s+(\S+)\s+(?:order|degree)\s+(\d{1,2})",
        text,
        re.I,
    )
    if taylor:
        return f"series({taylor[1]},x,{taylor[2]},{int(taylor[3]) + 1})"
    ops = [
        (r"(?:eigenvalues(?: of)?\s+|特征值\s*)(.+)", r"eigenvalues(\1)"),
        (r"(?:eigenvectors(?: of)?\s+|特征向量\s*)(.+)", r"eigenvectors(\1)"),
        (r"(?:row reduce\s+|行最简形\s*)(.+)", r"rref(\1)"),
        (
            r"(domain|range|minimize|maximize)(?: of)?\s+(.+?)\s+(?:from|on)\s+(.+?)\s+to\s+(.+)",
            r"\1(\2,x,\3,\4)",
        ),
        (r"(domain|range|minimize|maximize)(?: of)?\s+(.+)", r"\1(\2,x)"),
        (r"定义域\s*(.+)", r"domain(\1,x)"),
        (r"值域\s*(.+)", r"range(\1,x)"),
        (r"(?:partial fractions(?: of)?\s+|部分分式\s*)(.+)", r"apart(\1,x)"),
        (
            r"(?:integrate|int)\s+(.+?)\s+from\s+([a-z])\s*=\s*(.+?)\s+to\s+(.+)",
            r"int(\1,\2,\3,\4)",
        ),
        (
            r"(?:numerically integrate|数值积分)\s*(.+?)\s*(?:from|从)\s*(.+?)\s*(?:to|到)\s*(.+)",
            r"nint(\1,x,\2,\3)",
        ),
        (
            r"(?:lim(?:it)?\s+|求极限\s*|极限\s*)(.+?)\s*(?:as|,)\s*(\w)\s*(?:->|→|趋于)\s*(.+?)\^?\+",
            r"rightlim(\1,\2,\3)",
        ),
        (
            r"(?:lim(?:it)?\s+|求极限\s*|极限\s*)(.+?)\s*(?:as|,)\s*(\w)\s*(?:->|→|趋于)\s*(.+?)\^?-",
            r"leftlim(\1,\2,\3)",
        ),
        (r"(?:mean(?: of)?\s+|平均值\s*)(.+)", r"mean(\1)"),
        (r"(?:median(?: of)?\s+|中位数\s*)(.+)", r"median(\1)"),
        (r"(?:standard deviation(?: of)?\s+|总体标准差\s*)(.+)", r"stdev(\1)"),
        (r"(?:gcd\s+|最大公约数\s*)(.+)", r"gcd(\1)"),
        (r"(?:lcm\s+|最小公倍数\s*)(.+)", r"lcm(\1)"),
        (r"(\d+)\s+choose\s+(\d+)", r"binomial(\1,\2)"),
        (r"d\^(\d+)/d([a-z])\^\1\s*(.+)", r"diff(\3,\2,\1)"),
        (r"(?:积分|定积分)\s*(.+?)\s*(?:,|从)\s*(.+?)\s*(?:到|至)\s*(.+)", r"int(\1,x,\2,\3)"),
        (
            r"(?:sum\s+|求和\s*)(.+?)\s*(?:from|,)\s*(\w)\s*=\s*(.+?)\s*(?:to|到|至|\.\.)\s*(.+)",
            r"sum(\1,\2,\3,\4)",
        ),
        (r"(?:求和|sum)\s*(\w)\s*=\s*(.+?)\s*(?:到|至|\.\.)\s*(\S+)\s+(.+)", r"sum(\4,\1,\2,\3)"),
        (
            r"(?:lim(?:it)?\s+|求极限\s*|极限\s*)(.+?)\s*(?:as|,)\s*(\w)\s*(?:->|→|趋于)\s*(.+)",
            r"limit(\1,\2,\3)",
        ),
        (
            r"(?:lim(?:it)?\s+|求极限\s*|极限\s*)(\w)\s*(?:->|→|趋于)\s*(\S+)\s+(.+)",
            r"limit(\3,\1,\2)",
        ),
        (
            r"(?:int(?:egrate)?\s+|积分\s*)(.+?)\s*d([a-z])\s+from\s+(.+?)\s+to\s+(.+)",
            r"int(\1,\2,\3,\4)",
        ),
        (r"(?:int(?:egrate)?\s+|积分\s*)(.+?)\s+from\s+(.+?)\s+to\s+(.+)", r"int(\1,x,\2,\3)"),
        (r"(?:int(?:egrate)?\s+|积分\s*)(.+?)\s*d([a-z])", r"int(\1,\2)"),
        (r"(?:integrate\s+|积分\s*)(.+)", r"int(\1,x)"),
        (r"d/d([a-z])\s*(.+)", r"diff(\2,\1)"),
        (r"(?:differentiate\s+|derivative of\s+|求导数\s*|求导\s*)(.+)", r"diff(\1,x)"),
        (r"(?:factor\s+|因式分解\s*)(.+)", r"factor(\1)"),
        (r"(?:expand\s+|展开\s*)(.+)", r"expand(\1)"),
        (r"(?:simplify\s+|化简\s*)(.+)", r"simplify(\1)"),
        (
            r"(?:sum\s+|求和\s*)(.+?)\s+(?:over\s+)?([a-z])\s*=\s*(.+?)\s*(?:to|到|至|\.\.)\s*(.+)",
            r"sum(\1,\2,\3,\4)",
        ),
    ]
    for pattern, replacement in ops:
        match = re.fullmatch(pattern, text, re.I)
        if match:
            return match.expand(replacement)
    if re.match(
        r"^(?:sum|integrate|derivative|lim|limit|solve|taylor|differentiate)\s+\w", text, re.I
    ):
        raise InputError("incompleteCommand")
    return text


def fmt(node, outer=0):
    op, *args = node

    def group(expr):
        return r"\left(" + expr + r"\right)"

    def wrap(expr, prec):
        return group(expr) if prec < outer else expr

    if op == "symbol":
        t = args[0]
        if t == "oo":
            return r"\infty "
        return "\\" + t + " " if t in GREEK or t == "pi" else t
    if op == "number":
        return args[0]
    if op == "neg":
        return wrap("-" + fmt(args[0], 25), 25)
    if op in ("+", "-", "*"):
        prec = 20 if op == "*" else 10
        sign = r"\cdot " if op == "*" else op
        return wrap(fmt(args[0], prec) + sign + fmt(args[1], prec + 1), prec)
    if op == "/":
        return r"\frac{" + fmt(args[0]) + "}{" + fmt(args[1]) + "}"
    if op == "^":
        return wrap(fmt(args[0], 31) + "^{" + fmt(args[1]) + "}", 30)
    if op == "matrix":
        return (
            r"\begin{bmatrix}"
            + r"\\".join("&".join(map(fmt, row)) for row in args[0])
            + r"\end{bmatrix}"
        )
    if op == "call":
        return fmt(("symbol", args[0])) + "'" * args[1] + group(fmt(args[2]))
    if op in ("sum", "prod", "diff", "int", "limit"):
        arities = {"sum": [4], "prod": [4], "int": [2, 4], "diff": [2, 3], "limit": [3]}
        if len(args) not in arities[op] or args[1][0] != "symbol" or not is_variable(args[1][1]):
            raise InputError("variableCount")
        body, var = fmt(args[0]), fmt(args[1])
        if op in ("sum", "prod"):
            result = (
                "\\"
                + op
                + "_{"
                + var
                + "="
                + fmt(args[2])
                + "}^{"
                + fmt(args[3])
                + "}"
                + fmt(args[0], 11)
            )
        elif op == "diff":
            order = "^{" + fmt(args[2]) + "}" if len(args) == 3 else ""
            result = r"\frac{d" + order + "}{d" + var + order + "}" + group(body)
        elif op == "int":
            bounds = "_{" + fmt(args[2]) + "}^{" + fmt(args[3]) + "}" if len(args) == 4 else ""
            result = r"\int" + bounds + " " + body + r"\,d" + var
        else:
            result = r"\lim_{" + var + r"\to " + fmt(args[2]) + "}" + fmt(args[0], 11)
        return group(result) if outer else result
    if op == "factorial" and len(args) == 1:
        return fmt(args[0], 40) + "!"
    if op == "sqrt" and len(args) == 1:
        return r"\sqrt{" + fmt(args[0]) + "}"
    if op == "root":
        return r"\sqrt[" + fmt(args[1]) + "]{" + fmt(args[0]) + "}"
    if op != "partial":
        op = ALIASES.get(op, op)
    name = (
        "\\" + op
        if op
        in ("sin", "cos", "tan", "ln", "log", "exp", "sinh", "cosh", "tanh", "cot", "sec", "csc")
        else r"\operatorname{" + op + "}"
    )
    return name + group(",".join(map(fmt, args)))


def canonical(tree):
    if not isinstance(tree, tuple):
        return tree
    if tree[0] == "diff" and len(tree) == 3:
        tree = (*tree, ("number", "1"))
    return tuple(map(canonical, tree))


def preview(source):
    try:
        ts = tokens(normalize(source))
        problem = compound(ts)
        if problem:
            text = render_compound(problem, fmt)
            if compound(tokens(text)) != problem:
                raise InputError("groupEquations")
            return {"latex": text}
        lhs, op, rhs = split_relation(ts)
        text = ""
        if op:
            if (
                len(lhs) == 4
                and is_variable(lhs[0])
                and lhs[1] == "("
                and is_variable(lhs[2])
                and lhs[3] == ")"
            ):
                text = fmt(("call", lhs[0], 0, ("symbol", lhs[2])))
            else:
                text = fmt(Parser(lhs).parse())
            text += {"<=": r"\le ", ">=": r"\ge ", "!=": r"\ne "}.get(op, op)
        tree = Parser(rhs).parse()
        text += fmt(tree)
        # Reject transformations that don't survive a round trip.
        _, back, result = split_relation(tokens(text))
        if back != op:
            raise InputError("relationSymbol")
        if canonical(Parser(result).parse()) != canonical(tree):
            raise InputError("ambiguous")
        return {"latex": text}
    except InputError as exc:
        return present({"error": exc.args})
    except (RecursionError, TypeError, ValueError, IndexError):
        return present({"error": "parseFailure"})
