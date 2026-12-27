"""Translate a limited set of square-bracket mathematical calls to the local grammar."""

import re

from .parser import InputError, is_variable, tokens

HEAD = re.compile(r"\b([A-Z][a-zA-Z]*)\s*\[")
CALLS = {
    k: k.lower()
    for k in """Sin Cos Tan Cot Sec Csc ArcSin ArcCos ArcTan Sinh Cosh Tanh Exp
Sqrt Abs Log Re Im Arg Conjugate Sign Floor Factorial Binomial GCD LCM Factor Expand Simplify
Det Transpose Eigenvalues Eigenvectors Dot Cross Norm Mean Median Erf Erfc Zeta Discriminant Resultant
Maximize Minimize Apart Grad Curl""".split()
}
CALLS.update(
    Inverse="inv",
    MatrixRank="rank",
    RowReduce="rref",
    Tr="trace",
    NullSpace="nullspace",
    Gamma="Gamma",
    BesselJ="besselj",
    BesselY="bessely",
    Ceiling="ceil",
    Mod="modulus",
    LaplaceTransform="laplace",
    InverseLaplaceTransform="invlaplace",
    Div="divergence",
    Laplacian="laplacian",
    StandardDeviation="samplestdev",
    Variance="samplevar",
)


def split(text):
    level = 0
    parts = []
    start = 0
    for i, c in enumerate(text):
        if c in "([{":
            level += 1
        elif c in ")]}":
            level -= 1
        elif c == "," and not level:
            parts.append(text[start:i].strip())
            start = i + 1
    parts.append(text[start:].strip())
    if level or not all(parts):
        raise InputError("bracketArgs")
    return parts


def items(text):
    if not text.startswith("{") or not text.endswith("}"):
        raise InputError("braces")
    return split(text[1:-1])


def matrix(text):
    if not text.startswith("{"):
        return text
    rows = items(text)
    if rows[0].startswith("{"):
        return "[" + ";".join(",".join(items(r)) for r in rows) + "]"
    return "[" + ",".join(rows) + "]"


def convert(name, args):
    if name in {"Power", "Rational", "Subtract", "Divide"} and len(args) == 2:
        op = {"Power": "^", "Subtract": "-"}.get(name, "/")
        return f"(({args[0]}){op}({args[1]}))"
    if name in {"Plus", "Times"}:
        return "(" + ("+" if name == "Plus" else "*").join(f"({a})" for a in args) + ")"
    if name in {"Sum", "Product", "Integrate", "NIntegrate", "D", "Series"} and len(args) >= 2:
        op = {
            "Sum": "sum",
            "Product": "prod",
            "Integrate": "int",
            "NIntegrate": "nint",
            "D": "diff",
            "Series": "series",
        }[name]
        body = args[0]
        bounds = args[1:] if name == "D" else args[:0:-1]
        for bound in bounds:
            params = items(bound) if bound.startswith("{") else [bound]
            if name == "Series":
                if len(params) != 3 or not re.fullmatch(r"\d{1,2}", params[2]):
                    raise InputError("seriesArguments")
                params[2] = str(int(params[2]) + 1)
            body = op + "(" + body + "," + ",".join(params) + ")"
        return body
    if name == "Limit" and len(args) == 2:
        return "limit(" + args[0] + "," + args[1].replace("->", ",").replace("→", ",") + ")"
    if name == "Solve" and len(args) == 2:
        equations = args[0].replace("==", "=")
        if equations.startswith("{"):
            equations = items(equations)
            variables = items(args[1])
            if {t for t in tokens(",".join(equations)) if is_variable(t)} != set(variables):
                raise InputError("allUnknowns")
            return ",".join(equations)
        sides = equations.split("=")
        if len(sides) == 2:
            return f"solve(({sides[0]})-({sides[1]}),{args[1]})"
    if name not in CALLS:
        raise InputError("unsupportedBracket", name)
    if name in {"Mean", "Median", "Variance", "StandardDeviation"} and len(args) == 1:
        args = items(args[0])
    elif name in {"Grad", "Curl", "Div", "Laplacian"} and len(args) == 2:
        args = [matrix(args[0]), *items(args[1])]
    else:
        args = list(map(matrix, args))
    if name == "Log" and len(args) == 2:
        args.reverse()
    return CALLS[name] + "(" + ",".join(args) + ")"


def translate(text):
    if not HEAD.search(text):
        return text
    text = re.sub(r"\b(Pi|E|I)\b", lambda m: m[1].lower(), text)
    for _ in range(64):
        matches = list(HEAD.finditer(text))
        if not matches:
            return text
        head = matches[-1]
        depth = 1
        for i in range(head.end(), len(text)):
            depth += (text[i] == "[") - (text[i] == "]")
            if not depth:
                converted = convert(head[1], split(text[head.end() : i]))
                text = text[: head.start()] + converted + text[i + 1 :]
                break
        else:
            raise InputError("closeBracket")
    raise InputError("nesting")
