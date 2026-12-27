"""Calculus operators with scoped coordinates, interval checks and numerical estimates."""

import sympy as s

from .parser import InputError

VECTOR = {"grad", "gradient", "jacobian", "hessian", "curl", "laplacian", "divergence", "partial"}
SCALAR = {
    "domain",
    "range",
    "maximize",
    "minimize",
    "critical",
    "nsolve",
    "nint",
    "leftlim",
    "rightlim",
    "apart",
    "discriminant",
    "resultant",
    "laplace",
    "invlaplace",
}


def single_variable(body, x):
    if (
        body.expr.free_symbols.union(*(g.free_symbols for g in body.guards)) - {x}
        or body.expr.is_Matrix
    ):
        raise InputError("onlyOneVariable")


def region(body, x, interval=s.S.Reals):
    single_variable(body, x)
    domain = interval
    for g in body.guards:
        if g.has(s.sin, s.cos, s.tan, s.sec, s.cot, s.csc) and isinstance(g, s.Unequality):
            domain -= s.solveset(g.lhs - g.rhs, x, domain)
        else:
            domain = domain.intersect(g.as_set())
    if domain.has(s.ConditionSet):
        raise InputError("domainUnknown")
    return domain


def continuous(body, x, interval=s.S.Reals):
    return s.calculus.util.continuous_domain(body.expr, x, region(body, x, interval))


def real_domain(body, x, interval):
    # floor, ceiling and sign are defined at their discontinuities.
    if body.expr.func in {s.floor, s.ceiling, s.sign}:
        arg = body.expr.args[0]
        return s.calculus.util.continuous_domain(arg, x, region(body, x, interval))
    return continuous(body, x, interval)


def extrema(body, x, interval, op):
    domain = continuous(body, x, interval)
    if domain is s.S.EmptySet:
        raise InputError("emptyInterval")
    if op == "critical":
        derivative = body.expr.diff(x)
        return s.solveset(derivative, x, domain)
    image = s.calculus.util.function_range(body.expr, x, domain)
    if op == "range":
        return image
    best = image.sup if op == "maximize" else image.inf
    if image.contains(best) is not s.true:
        raise InputError("unattained")
    points = s.solveset(body.expr - best, x, domain)
    if points.has(s.ConditionSet):
        # For a differentiable function every attained global extremum
        # occurs at an interior stationary point or an included boundary.
        derivative = body.expr.diff(x)
        if s.calculus.util.continuous_domain(derivative, x, domain) == domain and not body.expr.has(
            s.Abs, s.sign, s.Piecewise
        ):
            candidates = s.solveset(derivative, x, domain).union(domain.boundary.intersect(domain))
            if isinstance(candidates, s.FiniteSet):
                hits = []
                for t in candidates:
                    equal = s.simplify(body.expr.subs(x, t) - best).equals(0)
                    if equal is None:
                        raise InputError("extremaUnknown")
                    if equal:
                        hits.append(t)
                points = s.FiniteSet(*hits)
    if points is s.S.EmptySet or points.has(s.ConditionSet):
        raise InputError("extremaUnknown")
    return s.Tuple(best, points)


def limit_at(body, x, point, side=None):
    if point.has(x):
        raise InputError("limitVariable")
    if side and point in (s.oo, -s.oo):
        raise InputError("infiniteDirection")
    if x.is_real and body.guards and point.is_extended_real and not point.free_symbols:
        local = [g for g in body.guards if g.free_symbols == {x}]
        if local and not any(g.has(s.sin, s.cos, s.tan) for g in local):
            domain = s.And(*local).as_set()
            for direction in [side] if side else ["-", "+"]:
                if point in (s.oo, -s.oo):
                    if (domain.sup if point == s.oo else domain.inf) != point:
                        raise InputError("infiniteDomain")
                    break
                approach = (
                    s.Interval.open(-s.oo, point)
                    if direction == "-"
                    else s.Interval.open(point, s.oo)
                )
                section = domain.intersect(approach)
                if section is s.S.EmptySet or section.closure.contains(point) is s.false:
                    raise InputError("limitDirection")
    if point in (s.oo, -s.oo) or side:
        result = s.limit(body.expr, x, point, dir=side or "+")
    else:
        left, right = [s.limit(body.expr, x, point, dir=d) for d in ("-", "+")]
        if left != right:
            if left.has(s.Limit) or right.has(s.Limit):
                raise InputError("limitUnknown")
            if (left - right).is_zero is False or {left, right} == {s.oo, -s.oo}:
                raise InputError("limitsDiffer")
            raise InputError("limitsUnverified")
        result = left
    if result.has(s.AccumBounds, s.zoo):
        raise InputError("limitOscillation")
    return result


def integrate_checked(body, expr, x, a, b):
    # Never combine divergent contributions on opposite sides of an interior pole.
    if not all(z.is_extended_real and z.is_number for z in (a, b)):
        if any(g.has(x) for g in body.guards):
            raise InputError("intervalDomain")
        return s.integrate(expr, (x, a, b))
    if a == b:
        if a.is_finite is not True or any(g.subs(x, a) is s.false for g in body.guards):
            raise InputError("endpointUndefined")
        return s.S.Zero
    lo, hi = s.Min(a, b), s.Max(a, b)
    interior = s.Interval.open(lo, hi)
    points = set()
    for g in body.guards:
        if x not in g.free_symbols:
            continue
        if g.free_symbols != {x}:
            raise InputError("integralParameters")
        if isinstance(g, s.Unequality):
            holes = s.solveset(g.lhs - g.rhs, x, interior)
        else:
            holes = interior - g.as_set()
        if holes is s.S.EmptySet:
            continue
        if not isinstance(holes, s.FiniteSet) or len(holes) > 12:
            raise InputError("intervalInvalid")
        points.update(holes)
    cuts = [lo, *sorted(points), hi]
    total = s.S.Zero
    for left, right in zip(cuts, cuts[1:]):
        part = s.integrate(expr, (x, left, right))
        if part.has(s.zoo, s.nan, s.AccumBounds) or part in (s.oo, -s.oo):
            raise InputError("improper")
        if points and (part.has(s.Integral) or part.is_finite is not True):
            raise InputError("improperUnknown")
        total += part
    return total if a == lo else -total


def numeric(body, x, params, op, digits):
    single_variable(body, x)
    if not all(p.is_real and p.is_finite and p.is_number for p in params):
        raise InputError("finiteGuess")
    if op == "nint" and len(params) == 2:
        a, b = params
        interval = s.Interval(s.Min(a, b), s.Max(a, b))
        if continuous(body, x, interval) != interval:
            raise InputError("numericContinuous")
        integral = s.Integral(body.expr, (x, a, b))
        try:
            result = integral.evalf(digits + 6, strict=True)
        except (s.PrecisionExhausted, ValueError):
            raise InputError("numericPrecision") from None
        if not result.is_finite or not result.is_number:
            raise InputError("numericInfinite")
        return result.evalf(digits)
    if op == "nsolve" and len(params) == 1:
        if not body.expr.has(x):
            raise InputError("missingVariable")
        try:
            root = s.nsolve(body.expr, x, params[0], prec=digits + 20, maxsteps=100)
        except (ValueError, ZeroDivisionError):
            raise InputError("rootFailure") from None
        if (
            not root.is_real
            or not root.is_finite
            or any(g.subs(x, root) is not s.true for g in body.guards)
        ):
            raise InputError("rootDomain")
        residual = body.expr.subs(x, root).evalf(digits + 12)
        if not residual.is_finite or abs(residual) > s.Rational(1, 10) ** digits:
            raise InputError("residualCheck")
        # A tiny residual alone also accepts escape to infinity (e.g. 1/x).
        slope = body.expr.diff(x).subs(x, root).evalf(digits + 12)
        if residual.is_zero is not True and (
            not slope.is_finite
            or slope.is_zero
            or abs(residual / slope) > s.Rational(1, 10) ** digits * max(1, abs(root))
        ):
            raise InputError("unstable")
        if body.expr.is_rational_function(x) and not s.cancel(body.expr).as_numer_denom()[0].has(x):
            raise InputError("noIsolatedRoot")
        return root.evalf(digits)
    raise InputError("numericSyntax")


def multivariate(op, f, xs):
    if len(xs) > 8 or (op != "partial" and len(set(xs)) != len(xs)):
        raise InputError("coordinateCount")
    if op in {"jacobian", "curl", "divergence"}:
        if not f.is_Matrix or min(f.shape) != 1:
            raise InputError("vectorField")
        jac = f.jacobian(xs)
        if op == "jacobian":
            return jac
        if len(f) != len(xs):
            raise InputError("vectorDimension")
        if op == "divergence":
            return jac.trace()
        if len(xs) != 3:
            raise InputError("curlDimension")
        return s.ImmutableMatrix(
            [jac[2, 1] - jac[1, 2], jac[0, 2] - jac[2, 0], jac[1, 0] - jac[0, 1]]
        )
    if op == "partial":
        return s.diff(f, *xs)
    if f.is_Matrix:
        raise InputError("scalarFunction")
    if op in {"gradient", "grad"}:
        return s.ImmutableMatrix([f.diff(x) for x in xs])
    if op == "laplacian":
        return sum(f.diff(x, 2) for x in xs)
    return s.ImmutableMatrix(s.hessian(f, xs))
