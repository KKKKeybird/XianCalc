"""Exact convergence tests for supported families, independent of symbolic summation."""

from dataclasses import dataclass
from functools import lru_cache

import sympy as s


@dataclass(frozen=True)
class Verdict:
    absolute: s.Basic
    conditional: s.Basic
    reason: str
    uniform: str = ""
    base: s.Expr | None = None
    center: s.Expr | None = None
    radius: s.Expr | None = None

    @property
    def domain(self):
        return s.Or(self.absolute, self.conditional)


def _linear_power(base, v, radius):
    """Return center and radius in the original coordinate, including z^(m*n)."""
    _, dependent = base.as_independent(v, as_Add=False)
    arg, power = dependent.as_base_exp()
    radius = radius / s.Abs(base / dependent)
    if not power.is_Integer or power <= 0:
        return None, None
    if not arg.has(v) or not arg.is_polynomial(v) or s.degree(arg, v) != 1:
        return None, None
    slope = arg.expand().coeff(v)
    center = s.cancel(-arg.subs(v, 0) / slope)
    return center, radius ** (1 / power) / s.Abs(slope)


def _power(term, n, lo, variable):
    """Factor a term as q^n times a product of polynomial powers and factorials.

    Without factorials the coefficient is asymptotic to C*n^-p with eventually
    constant phase; positive p also implies eventual monotone decay. With
    factorials use their exact integer steps in the ratio test.
    """
    q = s.S.One
    decay = s.S.Zero
    factorial_degree = 0
    scale = s.S.One
    prefactor = s.S.One
    fact = False
    log_decay = s.S.Zero
    for a in s.Mul.make_args(term):
        base, ex = a.as_base_exp()
        if not a.has(n):
            prefactor *= a
        elif ex.has(n) and not base.has(n):
            if not ex.is_polynomial(n) or s.degree(ex, n) != 1:
                return None
            step = ex.expand().coeff(n)
            offset = ex.subs(n, 0)
            if not step.is_Integer or not offset.is_Integer or abs(step) > 128 or abs(offset) > 128:
                return None
            q *= base**step
            prefactor *= base**offset
        elif base.func == s.factorial and ex.is_Integer:
            k = base.args[0]
            if not k.is_polynomial(n) or s.degree(k, n) != 1 or abs(ex) > 16:
                return None
            step = k.expand().coeff(n)
            if (
                not step.is_Integer
                or not 1 <= step <= 128
                or not k.subs(n, lo).is_Integer
                or k.subs(n, lo) < 0
            ):
                return None
            fact = True
            factorial_degree += step * ex
            scale *= step ** (step * ex)
        elif base == s.log(n) and ex.is_Rational and lo >= 2:
            log_decay -= ex
        elif ex.is_Rational and base.free_symbols == {n} and base.is_polynomial(n):
            if not s.Poly(base, n).domain.is_ZZ and not s.Poly(base, n).domain.is_QQ:
                return None
            decay -= s.degree(base, n) * ex
        else:
            return None

    if q.has(s.zoo, s.nan) or prefactor.has(s.zoo, s.nan):
        return None
    # A zero prefactor can introduce isolated extra points of convergence.
    if variable is not None and variable in prefactor.free_symbols:
        # A polynomial prefactor preserves local uniform convergence of an
        # entire series, including odd/even factorial expansions.
        if not (factorial_degree < 0 and prefactor.is_polynomial(variable)):
            return None
    elif prefactor.is_zero is not False:
        return None

    center = radius = None
    if variable is not None:
        center, radius = _linear_power(
            q,
            variable,
            s.oo if factorial_degree < 0 else s.S.Zero if factorial_degree > 0 else 1 / scale,
        )
    if factorial_degree and (lo < 0 or (variable is not None and not q.is_polynomial(variable))):
        return None
    if factorial_degree < 0:
        return Verdict(
            s.true,
            s.false,
            "ratioZero",
            "uniformBounded" if center is not None and variable.is_real else "",
            q,
            center,
            radius,
        )
    if factorial_degree > 0:
        return Verdict(s.Eq(q, 0), s.false, "ratioNonzero", "", q, center, radius)
    if fact:
        # Balanced factorial products require an additional boundary analysis.
        return None

    size = s.Abs(q)
    uniform = ""
    if decay > 1 or (decay == 1 and log_decay > 1):
        absolute = size <= 1
        conditional = s.false
        reason = "pComparison"
        if variable is not None:
            uniform = "uniformWeierstrass"
    elif decay > 0 or (decay == 0 and log_decay > 0):
        absolute = size < 1
        conditional = s.And(s.Eq(size, 1), s.Ne(q, 1))
        reason = "boundaryDirichlet"
        if variable is not None:
            uniform = "uniformAway"
    else:
        absolute = size < 1
        conditional = s.false
        reason = "ratioBoundary"
        if variable is not None:
            uniform = "uniformCompact"
    if log_decay:
        reason = "logComparison"
    if (
        variable is not None
        and center is not None
        and conditional is not s.false
        and q.is_polynomial(variable)
        and s.degree(q, variable) == 1
        and center.is_real
        and q.expand().coeff(variable).is_real
    ):
        uniform = "nonuniform"
    return Verdict(absolute, conditional, reason, uniform, q, center, radius)


def _trigonometric(term, n, x, lo):
    if not x.is_real or lo < 1:
        return None
    for func in (s.sin, s.cos):
        factor = func(n * x)
        if factor not in s.Mul.make_args(term):
            continue
        c = term / factor
        power = -c.as_powers_dict().get(n, s.S.Zero)
        if not power.is_Rational or not (c * n**power).is_number:
            return None
        if power > 1:
            return Verdict(
                s.true,
                s.false,
                "trigComparison",
                "uniformRealWeierstrass",
            )
        zero = s.Eq(s.sin(x), 0) if func == s.sin else s.false
        if power > 0:
            cond = s.Not(zero) if func == s.sin else s.Ne(s.cos(x), 1)
            return Verdict(
                zero,
                cond,
                "trigDirichlet",
                "uniformTrig",
            )
        return Verdict(zero, s.false, "termTest")
    return None


@lru_cache(maxsize=256)
def classify(term, n, lo):
    try:
        return _classify(term, n, lo)
    except (ValueError, TypeError, ArithmeticError, NotImplementedError, s.PolynomialError):
        return None


def _classify(term, n, lo):
    """None means the tests are inconclusive. Never infer divergence from it."""
    free = term.free_symbols - {n}
    if len(free) > 1 or s.count_ops(term) > 65 or term.has(s.Sum, s.Integral, s.Product):
        return None
    x = next(iter(free), None)
    if term.is_zero:
        return Verdict(s.true, s.false, "zeroTerms")
    if x is not None:
        if lo >= 1:
            p = x if x.is_real else s.re(x)
            if term == n ** (-x):
                return Verdict(p > 1, s.false, "pTest", "uniformHalfPlane")
            if term in (
                (-1) ** n * n ** (-x),
                (-1) ** (n + 1) * n ** (-x),
                -((-1) ** n) * n ** (-x),
            ):
                return Verdict(
                    p > 1,
                    s.And(p > 0, p <= 1),
                    "alternating",
                    "uniformPositive" if x.is_real else "",
                )
        trig = _trigonometric(term, n, x, lo)
        if trig:
            return trig
        if x.is_real and lo >= 1 and term == 1 / (n**2 + x**2):
            return Verdict(s.true, s.false, "squareBound", "uniformReal")
    return _power(term, n, lo, x)


def report(verdict, variable, guards, tex, complex_mode, restrictions=()):
    """Materialize intervals only in the real single-variable case."""
    cards = []

    def formula(title, expr):
        cards.append({"title": title, "latex": expr if isinstance(expr, str) else tex(expr)})

    def note(title, text):
        cards.append({"title": title, "text": text})

    if variable is None:
        if verdict.conditional is s.true:
            note("convergenceType", "conditional")
        elif verdict.absolute is s.true:
            note("convergenceType", "absolute")
        note("criterion", verdict.reason)
        return cards

    domain = s.And(*guards)

    def zone(test):
        if test is s.true:
            return s.S.Complexes if complex_mode else s.S.Reals
        if test is s.false:
            return s.S.EmptySet
        if not complex_mode and not test.has(s.sin, s.cos) and test.free_symbols == {variable}:
            try:
                result = test.as_set()
                if isinstance(result, (s.Interval, s.FiniteSet, s.Union)) or result is s.S.EmptySet:
                    return result
            except (ValueError, TypeError, NotImplementedError, AttributeError):
                pass
        return test

    valid = zone(domain)
    if not complex_mode and isinstance(valid, s.Set):
        formula(
            "realInterval"
            if valid is not s.S.Reals and not isinstance(valid, s.FiniteSet)
            else "convergenceDomain",
            valid,
        )
    else:
        formula("convergenceDomain", valid)
    if verdict.radius is not None and verdict.center is not None:
        formula(
            "radius",
            tex(variable) + "_0=" + tex(verdict.center) + r",\qquad R=" + tex(verdict.radius),
        )
    absolute = (
        valid if verdict.conditional is s.false else zone(s.And(*restrictions, verdict.absolute))
    )
    conditional = zone(s.And(*restrictions, verdict.conditional))
    if absolute == valid and conditional is s.S.EmptySet:
        note("convergenceType", "absoluteEverywhere")
    elif absolute is not s.S.EmptySet:
        formula("absolute", absolute)
    if conditional is not s.S.EmptySet:
        formula("conditional", conditional)
    if not complex_mode and isinstance(valid, s.Set):
        boundary = valid.boundary
        if isinstance(boundary, s.FiniteSet) and len(boundary) <= 4:
            for point in sorted(boundary, key=s.default_sort_key):
                if point.is_finite is not True:
                    continue
                result = domain.subs(variable, point)
                if s.And(*restrictions).subs(variable, point) is s.false:
                    status = "undefinedTerm"
                elif result is s.false:
                    status = "divergent"
                elif verdict.absolute.subs(variable, point) is s.true:
                    status = "absolute"
                elif verdict.conditional.subs(variable, point) is s.true:
                    status = "conditional"
                else:
                    continue
                cards.append(
                    {"title": "boundary", "latex": tex(s.Eq(variable, point)), "text": status}
                )
    note("criterion", verdict.reason)
    if verdict.uniform and not restrictions:
        note("uniform", verdict.uniform)
    return cards
