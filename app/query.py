"""Optional follow-up results for a single, isolated calculation.

The first answer is returned by Worksheet before this module is called.
No plot or previous worksheet binding is needed to build a report.
"""

import sympy as s

from .calculus import multivariate, numeric
from .mathcore import Environment
from .operators import linear
from .parser import Parser, split_relation, tokens
from .sums import sum_cards
from .worksheet import analysis, approx, evaluate_line, tex


def query_mode(text):
    """Interpret x=2 as an equation but preserve explicit := and f(x)=... ."""
    lhs, op, rhs = split_relation(tokens(text))
    if op == "=" and len(lhs) == 1 and (lhs[0] != "y" or "x" not in rhs):
        return "equation"
    return "auto"


def followups(entry, latex, complex_mode, digits):
    if entry.cards is not None:
        return entry.cards
    answer = entry.answer
    if not answer or "error" in entry.output:
        return []
    expr = answer.expr
    kind = entry.output["kind"]
    cards = []

    def add(title, compute):
        try:
            result = compute()
            if result is None:
                return
            text = result if isinstance(result, str) else tex(result)
            if text and len(text) <= 900:
                cards.append({"title": title, "latex": text})
        except (ValueError, TypeError, NotImplementedError, ArithmeticError, AttributeError):
            return

    if answer.series:
        return sum_cards(answer, tex, complex_mode)

    if isinstance(expr, s.Set):
        if isinstance(expr, s.FiniteSet) and len(expr) <= 12 and all(e.is_number for e in expr):
            if any(approx(e, digits) for e in expr):
                add("approxSolutions", lambda: s.FiniteSet(*(s.N(e, digits) for e in expr)))
        if not complex_mode and expr is s.S.EmptySet and kind in ("equation", "solve"):

            def alternative():
                other = evaluate_line(latex, "equation", Environment(True), digits)
                if (
                    other.answer
                    and not other.answer.expr.has(s.ConditionSet)
                    and other.answer.expr is not s.S.EmptySet
                ):
                    return other.output["exact"]

            add("complexSolutions", alternative)
        if (
            kind == "equation"
            and expr.has(s.ConditionSet)
            and entry.plot
            and entry.var
            and not complex_mode
        ):

            def samples():
                roots = []
                for seed in [0, 1, -1, 3, -3]:
                    try:
                        z = numeric(entry.plot, entry.var, [s.Integer(seed)], "nsolve", digits)
                    except (ValueError, TypeError, NotImplementedError, ArithmeticError):
                        continue
                    if all(abs(r - z) > 10 ** (2 - digits) for r in roots):
                        roots.append(z)
                return s.FiniteSet(*roots) if roots else None

            add("sampleRoots", samples)
        if kind == "equation" and entry.plot:
            add("rearranged", lambda: tex(entry.plot.expr) + "=0")
            if (
                entry.var
                and entry.plot.expr.is_polynomial(entry.var)
                and s.degree(entry.plot.expr, entry.var) <= 8
            ):
                factored = s.factor(entry.plot.expr)
                if factored != entry.plot.expr:
                    add("factor", lambda: tex(factored) + "=0")
        return cards

    if expr.is_Matrix:
        rows, cols = expr.shape
        add("dimensions", lambda: rf"{rows}\times {cols}")
        add("rank", expr.rank)
        if rows == cols:
            add("determinant", expr.det)
            add("trace", expr.trace)
            if rows <= 4 and expr.det().is_zero is False:
                add("inverse", expr.inv)
        add("transpose", lambda: expr.T)
        if not expr.free_symbols and max(rows, cols) <= 5:
            add("rref", lambda: linear("rref", [expr]))
            if expr.rank() < cols:
                add("nullspace", lambda: linear("nullspace", [expr]))
            if rows == cols:
                add("charpoly", lambda: linear("charpoly", [expr]))
                add("eigenvalues", lambda: linear("eigenvalues", [expr]))
                if rows <= 3:
                    add("eigenvectors", lambda: linear("eigenvectors", [expr]))
        if min(rows, cols) == 1:
            add("norm", expr.norm)
        return cards

    if kind in {"maximize", "minimize"}:
        add("extreme", lambda: expr[0])
        add("argExtreme", lambda: expr[1])
        return cards
    if kind in ("int", "diff", "limit", "sum", "prod", "series"):
        # Use the already parsed grammar for the submitted formula. Never evaluate
        # copied LaTeX result strings or concatenate them into a Python program.
        _, op, rhs = split_relation(tokens(latex))
        if not op:
            tree = Parser(rhs).parse()
            env = Environment(complex_mode)
            body = env.evaluate(tree[1])
            x = env.evaluate(tree[2]).expr
            if kind == "int" and len(tree) == 5 and not expr.has(s.Integral):

                def primitive():
                    antiderivative = s.integrate(body.expr, x)
                    if not antiderivative.has(s.Integral):
                        return tex(antiderivative) + " + C"

                if s.count_ops(body.expr) < 20:
                    add("primitive", primitive)
            if kind == "limit" and not expr.has(s.Limit):
                z = env.evaluate(tree[3]).expr
                if z.is_finite:
                    add("leftLimit", lambda: s.limit(body.expr, x, z, dir="-"))
                    add("rightLimit", lambda: s.limit(body.expr, x, z, dir="+"))
            if kind == "diff" and len(tree) == 4 and env.evaluate(tree[3]).expr > 1:
                add("firstDerivative", lambda: s.diff(body.expr, x))
            if kind in ("sum", "prod") and len(tree) == 5:
                lo, hi = (env.evaluate(n).expr for n in tree[3:])
                if lo.is_Integer and (hi is s.oo or hi.is_Integer and hi >= lo + 2):
                    terms = [tex(body.expr.subs(x, lo + i)) for i in range(3)]
                    add("firstTerms", lambda: r",\quad ".join(terms))
            if kind == "int" and len(tree) == 3:
                return cards
            if cards:
                return cards

    if entry.plot and entry.var:
        cards.extend(analysis(entry.plot, entry.var, complex_mode))
        if expr.is_polynomial(entry.var) and s.degree(expr, entry.var) in range(2, 9):
            expanded = s.expand(expr)
            if expanded != expr:
                add("expand", lambda: expanded)
        return cards

    if (
        kind == "expr"
        and 2 <= len(expr.free_symbols) <= 4
        and s.count_ops(expr) < 30
        and not expr.has(s.Sum, s.Integral)
    ):
        coords = sorted(expr.free_symbols, key=s.default_sort_key)
        add("coordinates", lambda: s.Tuple(*coords))
        add("gradient", lambda: multivariate("grad", expr, coords))
        add("hessian", lambda: multivariate("hessian", expr, coords))
        add("laplacian", lambda: multivariate("laplacian", expr, coords))
    if expr.is_Integer and 1 < abs(expr) < 10**12:
        factors = s.factorint(abs(int(expr)))
        if len(factors) > 1 or max(factors.values()) > 1:
            text = r" \cdot ".join(
                str(p) if n == 1 else rf"{p}^{{{n}}}" for p, n in sorted(factors.items())
            )
            add("primeFactors", lambda: ("-" if expr < 0 else "") + text)
    elif expr.is_Rational and not expr.is_Integer and abs(expr) > 1:
        magnitude = abs(expr)
        whole = s.floor(magnitude)
        add(
            "mixedNumber",
            lambda: ("-" if expr < 0 else "") + tex(whole) + r"\," + tex(magnitude - whole),
        )
    elif expr.is_number and expr.is_real is False and expr.is_finite:
        add("modulus", lambda: s.Abs(expr))
        add("argument", lambda: s.arg(expr))
        add("conjugate", lambda: s.conjugate(expr))
    elif len(expr.free_symbols) > 1 and expr.is_polynomial() and s.count_ops(expr) < 22:
        add("factor", lambda: s.factor(expr) if s.factor(expr) != expr else None)
    return cards
