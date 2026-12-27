"""Incremental worksheet evaluation and contextual analysis."""

import math
from dataclasses import dataclass
from functools import lru_cache

import sympy as s

from .mathcore import Environment, Function, Value, root_set, simplified, symbol, value
from .messages import present
from .parser import InputError, Parser, is_variable, split_relation, tokens
from .sums import sum_cards


def tex(expr):
    rendered = s.latex(
        expr,
        inv_trig_style="full",
        mat_delim="(",
        mat_str="matrix",
        fold_short_frac=False,
        imaginary_unit="i",
    )
    if len(rendered) > 3500:
        raise InputError("resultLength")
    return rendered


def condition(g):
    if isinstance(g, s.Unequality) and len(g.free_symbols) == 1:
        var = next(iter(g.free_symbols))
        term = g.lhs - g.rhs
        if term.is_polynomial(var) and s.degree(term, var) == 1:
            return s.Ne(var, -term.subs(var, 0) / term.coeff(var))
    return g


def details(v):
    return r",\quad ".join(tex(condition(g)) for g in v.guards)


def approx(expr, digits):
    if (
        not expr.is_number
        or expr.is_Integer
        or expr in (s.oo, -s.oo)
        or expr.has(s.Integral, s.Sum, s.Product, s.Limit, s.Derivative)
    ):
        return ""
    n = s.N(expr, digits)
    if n.is_finite is not True:
        return ""
    result = tex(n)
    return result if result != tex(expr) else ""


@dataclass
class Entry:
    output: dict
    plot: Value | None = None
    var: s.Symbol | None = None
    answer: Value | None = None
    cards: list | None = None


def evaluate_line(text, mode, env, digits):
    from . import calculus, operators
    from .relations import compound
    from .systems import solve_problem

    problem = compound(tokens(text))
    if problem:
        exact, result, extras, note = solve_problem(problem, env, tex)
        row = dict(kind=problem[0], exact=exact, guards="", approx="", name="")
        if result is s.S.EmptySet:
            row["note"] = "noSolution"
        elif note:
            row["note"] = note
        return Entry(
            row,
            answer=value(result),
            cards=[{"title": label, "latex": tex(v)} for label, v in extras],
        )
    if mode == "query":
        from .query import query_mode

        mode = query_mode(text)
    lhs, relation, rhs = split_relation(tokens(text))
    if not rhs:
        return Entry({})
    scalar = len(lhs) == 1 and is_variable(lhs[0])
    function = (
        len(lhs) == 4
        and lhs[1] == "("
        and lhs[3] == ")"
        and is_variable(lhs[0])
        and is_variable(lhs[2])
    )
    define = (
        relation in ("=", ":=")
        and mode != "equation"
        and (mode == "define" or relation == ":=" or (mode == "auto" and (scalar or function)))
    )
    if define and not (scalar or function):
        raise InputError("definitionSyntax")
    name = lhs[0] if define else ""
    var = symbol(lhs[2], env.complex) if define and function else None
    shadow = {var.name} if var else set()
    if define and function and name == var.name:
        raise InputError("sameName")
    if define and name in rhs and name not in shadow:
        raise InputError("selfReference")
    tree = Parser(rhs, env.functions).parse()
    if relation and not define:
        xtokens = [t for t in lhs + rhs if is_variable(t) and t not in env.functions]
        if "x" in xtokens:
            shadow.add("x")
        elif scalar:
            shadow.add(lhs[0])
    raw = env.evaluate(tree, shadow)
    kind = "expr"
    answer = (
        simplified(raw)
        if tree[0]
        not in (
            "factor",
            "expand",
            "series",
            "apart",
            "expandtrig",
            "together",
            "cancel",
            "nint",
            "nsolve",
        )
        else raw
    )
    caption = ""
    if relation and not define:
        orig = env.evaluate(Parser(lhs, env.functions).parse(), shadow)
        dif = value(orig.expr - raw.expr, orig.guards + raw.guards)
        variables = (dif.expr.free_symbols | orig.expr.free_symbols | raw.expr.free_symbols).union(
            *(g.free_symbols for g in dif.guards)
        )
        if relation not in ("=", ":="):
            if env.complex or len(variables) > 1 or dif.expr.is_extended_real is False:
                raise InputError("realInequality")
            test = {"<": s.Lt, ">": s.Gt, "<=": s.Le, ">=": s.Ge, "!=": s.Ne}[relation](dif.expr, 0)
            if not variables:
                return Entry(
                    {
                        "kind": "check",
                        "text": {s.true: "inequalityTrue", s.false: "inequalityFalse"}.get(
                            test, "undetermined"
                        ),
                    }
                )
            var = next(iter(variables))
            if dif.expr.has(s.sin, s.cos, s.tan, s.cot, s.sec, s.csc):
                raise InputError("periodicDomain")
            roots = s.And(test, *dif.guards).as_set()
            if roots.has(s.ConditionSet):
                raise InputError("unknownInequality")
            return Entry(
                {
                    "kind": "inequality",
                    "exact": tex(var) + r"\in " + tex(roots),
                    "name": "",
                    "guards": "",
                    "approx": "",
                },
                None,
                None,
                value(roots),
            )
        if not variables:
            verdict = dif.expr.equals(0)
            return Entry(
                {
                    "kind": "check",
                    "text": {True: "equal", False: "unequal", None: "undetermined"}[verdict],
                }
            )
        var = next((x for x in variables if x.name == "x"), sorted(variables, key=str)[0])
        roots = root_set(dif, var, env.complex)
        caption = tex(var) + r"\in "
        answer = value(roots, [g for g in dif.guards if var not in g.free_symbols])
        kind = "equation"
        graph = simplified(dif)
    else:
        graph = answer
        if define:
            kind = "function" if function else "variable"
        elif tree[0] in ("diff", "int", "limit", "sum", "prod", "series", "solve"):
            kind = tree[0]
        elif tree[0] in calculus.VECTOR | calculus.SCALAR | operators.LINEAR | operators.STATS:
            kind = tree[0]
        elif answer.expr.is_Matrix:
            kind = "matrix"

    expr = answer.expr
    output = dict(
        kind=kind,
        exact=caption + tex(expr),
        approx=approx(expr, digits),
        guards=details(answer),
        name=name,
    )
    labels = {
        "minimize": "minimumNote",
        "maximize": "maximumNote",
        "eigenvalues": "eigenvalueNote",
        "eigenvectors": "eigenvectorNote",
        "nsolve": "rootNote",
        "nint": "integralNote",
        "nullspace": "basisNote",
        "critical": "stationaryNote",
        "domain": "domainNote",
        "linsolve": "linearNote",
    }
    if kind in labels:
        output["note"] = labels[kind]
    if kind in {"nsolve", "nint"} or expr.has(s.Float):
        output["exact"] = r"\approx " + output["exact"]
        output["approx"] = ""
        output["numeric"] = True
    if answer.series:
        output["infiniteSum"] = True
        if (
            answer.series.verdict or answer.series.geometric_criterion
        ) and answer.series.condition is not s.true:
            output["convergence"] = True
    if (
        kind == "int"
        and isinstance(expr, s.Integral)
        and len(expr.limits) == 1
        and len(expr.limits[0]) == 3
        and not expr.free_symbols
        and not env.complex
    ):
        x, a, b = expr.limits[0]
        try:
            integrand = env.evaluate(tree[1], shadow | {x.name})
            output["approx"] = tex(calculus.numeric(integrand, x, [a, b], "nint", digits))
        except (ValueError, ArithmeticError, NotImplementedError, TypeError):
            pass
    if answer.constant and not expr.has(s.Integral):
        output["exact"] += r" + C"
    if expr.has(s.ConditionSet, s.Integral, s.Sum, s.Product, s.Limit, s.Derivative):
        output["note"] = "symbolic"
    if expr.has(s.Integral) and output["approx"]:
        output["note"] = "integralEstimate"
    if answer.series and expr.has(s.Sum):
        output["note"] = "convergenceKnown" if answer.series.verdict else "convergenceUnknown"
    if expr is s.S.EmptySet and kind == "nullspace":
        output["note"] = "emptyBasis"
    if expr is s.S.EmptySet and kind not in {"nullspace", "critical", "domain", "range"}:
        output["note"] = "noSolution"
    free = graph.expr.free_symbols.union(*(g.free_symbols for g in graph.guards))
    if var is None and len(free) == 1:
        var = next(iter(free))
    if (
        not var
        or free - {var}
        or graph.expr.is_Matrix
        or isinstance(graph.expr, (s.Set, s.Tuple))
        or graph.expr.has(s.Integral, s.Sum, s.Product, s.Limit, s.Order, s.Derivative)
    ):
        graph = var = None
    else:
        output["axis"] = tex(var)
        output["graph"] = tex(graph.expr)
    if define:
        key = lhs[0]
        if function:
            env.names.pop(key, None)
            env.functions[key] = Function(symbol(lhs[2], env.complex), answer)
            output["label"] = tex(symbol(key)) + "(" + tex(symbol(lhs[2])) + ")"
        else:
            env.functions.pop(key, None)
            env.names[key] = answer
            output["label"] = tex(symbol(key))
    return Entry(output, graph, var, answer)


def failure(exc):
    if isinstance(exc, InputError):
        return exc.args
    if isinstance(exc, (ZeroDivisionError, s.matrices.exceptions.NonInvertibleMatrixError)):
        return "undefinedOrSingular"
    if isinstance(exc, s.matrices.exceptions.ShapeError):
        return "shape"
    if isinstance(exc, (OverflowError, RecursionError)):
        return "overflow"
    return "calculationFailed"


@lru_cache(maxsize=128)
def analysis(v, x, complex_mode):
    result = []
    expr = v.expr
    if x is None:
        return result

    def add(label, get):
        try:
            value_ = get()
            if isinstance(value_, str):
                text = value_
            elif value_ is None or value_.has(s.ConditionSet, s.Integral, s.Derivative):
                return
            else:
                text = tex(value_)
            if len(text) < 480:
                result.append({"title": label, "latex": text})
        except Exception:
            # One unsupported transform must not hide the other results.
            pass

    @lru_cache(maxsize=1)
    def domain():
        from .calculus import continuous

        return continuous(v, x)

    if not complex_mode:
        add("continuity", domain)
    add("firstDerivative", lambda: s.diff(expr, x))
    add("secondDerivative", lambda: s.diff(expr, x, 2))
    add("zeros", lambda: root_set(v, x, complex_mode))
    if expr.is_polynomial(x) and 1 <= s.degree(expr, x) <= 6:
        add("stationary", lambda: root_set(Value(s.diff(expr, x), v.guards), x, complex_mode))
        factor = s.factor(expr)
        if factor != expr:
            add("factor", lambda: factor)
    if (
        not complex_mode
        and expr.has(x)
        and s.count_ops(expr) <= 15
        and not expr.has(s.Piecewise, s.Mod)
    ):
        if expr.is_rational_function(x) and max(s.degree(p, x) for p in expr.as_numer_denom()) <= 4:
            derivative = expr.diff(x)

            def sign_set(sign):
                points = domain().intersect(sign.as_set())
                return None if points is s.S.EmptySet else points

            add("positiveDerivative", lambda: sign_set(derivative > 0))
            add("negativeDerivative", lambda: sign_set(derivative < 0))
            if not expr.is_polynomial(x):
                add("apart", lambda: s.apart(expr, x) if s.apart(expr, x) != expr else None)

                def asymptote():
                    a, b = s.cancel(expr).as_numer_denom()
                    if b.has(x):
                        quotient = s.div(a, b, x)[0]
                        if s.degree(quotient, x) <= 1:
                            return "y=" + tex(quotient)

                add("asymptote", asymptote)
            add("realRange", lambda: s.calculus.util.function_range(expr, x, domain()))
        if not v.guards and expr.has(s.sin, s.cos):
            add("period", lambda: s.calculus.util.periodicity(expr, x))
    if s.count_ops(expr) < 22:

        def primitive():
            f = s.integrate(expr, x)
            if not f.has(s.Integral):
                return tex(f) + " + C"

        add("indefiniteIntegral", primitive)
    return result


@lru_cache(maxsize=128)
def sampler(v, x):
    # All identifiers originate from the parser's finite whitelist, never Python text.
    args = [v.expr, *v.guards]
    fn = s.lambdify([x], args, modules="math", dummify=True, docstring_limit=0)
    zeros = set()
    for guard in v.guards:
        if isinstance(guard, s.Unequality):
            z = guard.lhs - guard.rhs
            if z.is_polynomial(x) and s.degree(z, x) <= 5:
                roots = s.solveset(z, x, s.S.Reals)
                if isinstance(roots, s.FiniteSet):
                    zeros.update(roots)
    holes, poles = [], []
    for z in zeros:
        num = v.expr.subs(x, z)
        if (
            num.is_real
            and num.is_finite
            and all(
                not (g.subs(x, z) is s.false and not isinstance(g, s.Unequality)) for g in v.guards
            )
        ):
            holes.append([float(z), float(num)])
        else:
            poles.append(float(z))
    return fn, holes, poles


def plot(v, x, left, right, count):
    fn, holes, poles = sampler(v, x)

    def point(t):
        try:
            y, *valid = fn(t)
            if not all(valid):
                # A removable singularity is drawn separately on the continuous curve.
                if not any(abs(t - h[0]) < 1e-12 for h in holes):
                    return None
            y = float(y)
            if math.isfinite(y) and abs(y) <= 1e12:
                return y
        except (ArithmeticError, ValueError, TypeError, NameError):
            pass
        return None

    step = (right - left) / count
    ys = []
    for i in range(count + 1):
        t = left + i * step
        y = point(t)
        if y is not None and i and ys[-1] is not None:
            prev = ys[-1]
            if any(t - step < p <= t for p in poles):
                y = None
            elif abs(y - prev) > 1:
                mid = point(t - step / 2)
                if mid is None or abs(mid - (y + prev) / 2) > abs(y - prev) * 0.45:
                    y = None
        ys.append(y)
    return dict(values=ys, holes=holes, left=left, right=right)


class Worksheet:
    def __init__(self):
        self.opts = None
        self.keys = []
        self.entries = []
        self.envs = []

    def prepare(self, req):
        items = req["items"]
        if not isinstance(items, list) or len(items) > 80:
            raise InputError("rowLimit")
        opts = (req.get("domain") == "complex", max(3, min(100, int(req.get("digits", 12)))))
        keys = [(r["latex"], r.get("mode", "auto")) for r in items]
        i = 0
        if opts == self.opts:
            while i < min(len(keys), len(self.keys)) and keys[i] == self.keys[i]:
                i += 1
        self.opts = opts
        self.keys = self.keys[:i]
        self.envs = self.envs[:i]
        self.entries = self.entries[:i]
        env = self.envs[-1] if i else Environment(*opts)
        for key in keys[i:]:
            new_env = env.copy()
            try:
                entry = evaluate_line(*key, new_env, opts[1])
                env = new_env
            except Exception as exc:
                entry = Entry({"error": failure(exc)})
            self.keys.append(key)
            self.envs.append(env)
            self.entries.append(entry)

    def handle(self, req):
        reply = self._handle(req)
        for field in ("rows", "cards"):
            if field in reply:
                reply[field] = [present(row) for row in reply[field]]
        return reply

    def _handle(self, req):
        self.prepare(req)
        if req["action"] == "calc":
            return {"rows": [e.output for e in self.entries]}
        if req["action"] == "details":
            from .query import followups

            if len(self.entries) != 1 or self.keys[0][1] != "query":
                raise InputError("singleQuery")
            return {"cards": followups(self.entries[0], self.keys[0][0], *self.opts)}
        if req["action"] == "analyze":
            e = self.entries[req["index"]]
            if e.cards is not None:
                return {"cards": e.cards}
            if e.answer and e.answer.expr.is_Matrix:
                from .query import followups

                return {"cards": followups(e, self.keys[req["index"]][0], *self.opts)}
            if e.answer and e.answer.series:
                return {"cards": sum_cards(e.answer, tex, self.opts[0])}
            return {"cards": analysis(e.plot, e.var, self.opts[0]) if e.plot else []}
        if req["action"] == "plot":
            left, right = float(req["left"]), float(req["right"])
            if not -1e6 <= left < right <= 1e6 or right - left < 1e-6:
                raise InputError("plotRange")
            count = min(max(120, int(req["count"])), 2400)
            curves = []
            for i in req["indices"][:10]:
                e = self.entries[i]
                if e.plot:
                    try:
                        curves.append({"index": i, **plot(e.plot, e.var, left, right, count)})
                    except Exception:
                        continue
            return {"curves": curves}
        raise InputError("unknownAction")
