"""Keep a sum's convergence criterion separate from its closed form."""

from dataclasses import dataclass

import sympy as s

from .convergence import Verdict, classify, report
from .parser import InputError


@dataclass(frozen=True)
class InfiniteSum:
    term: s.Expr
    index: s.Symbol
    lower: s.Integer
    condition: s.Basic
    ratio: s.Expr | None = None
    verdict: Verdict | None = None

    @property
    def geometric_criterion(self):
        # A separate parameter may zero a prefactor even when |q| >= 1.
        if self.ratio is None:
            return False
        first = self.term.subs(self.index, self.lower)
        return first.is_zero is False or first == self.ratio**self.lower or first == 1

    def partial(self, k):
        """Geometric partial sum up to index k, for ratio != 1."""
        first = self.term.subs(self.index, self.lower)
        return s.factor_terms(
            s.cancel(first / (1 - self.ratio)) * (1 - self.ratio ** (k - self.lower + 1))
        )


def index_conditions(guards, index, lo, hi):
    """Check index-only restrictions on the integer range, not the real line."""
    conditions = []
    for guard in guards:
        if index not in guard.free_symbols:
            conditions.append(guard)
            continue
        if lo.is_Integer and lo >= 0:
            j = s.Dummy("j", integer=True, nonnegative=True)
            reduced = guard.xreplace({index: j + lo})
            if reduced is s.true:
                continue
            if isinstance(guard, s.Unequality) and guard.rhs == 0:
                base, power = guard.lhs.as_base_exp()
                if base == index and lo > 0 and power.is_Symbol:
                    # n^z = exp(z log n) is nonzero for positive n.
                    continue
                if (
                    index not in base.free_symbols
                    and power.has(index)
                    and power.is_polynomial(index)
                    and power != 0
                ):
                    if hi is s.oo:
                        conditions.append(s.Ne(base, 0))
                        continue
        try:
            invalid = s.Range(lo, hi + 1).intersect(s.S.Reals - guard.as_set())
        except (TypeError, NotImplementedError, ValueError):
            raise InputError("sumDomain") from None
        if invalid is not s.S.EmptySet:
            raise InputError("rangeTerms")
    return conditions


def geometric_ratio(term, index):
    """Recognize products of fixed bases raised to affine integer exponents."""
    factors = []
    for factor in s.Mul.make_args(term):
        if not factor.has(index):
            continue
        if not factor.is_Pow or factor.base.has(index):
            return None
        exponent = factor.exp
        if not exponent.is_polynomial(index) or s.degree(exponent, index) != 1:
            return None
        slope = exponent.expand().coeff(index)
        if not slope.is_Integer:
            return None
        factors.append(factor.base**slope)
    return s.Mul(*factors) if factors else None


def infinite_sum(term, index, lo):
    if not lo.is_Integer:
        raise InputError("integerLower")
    if abs(lo) > 10000:
        raise InputError("lowerTooLarge")
    verdict = classify(term, index, lo)
    ratio = geometric_ratio(term, index)
    if ratio is not None:
        first = term.subs(index, lo)
        if first.has(s.nan, s.zoo) or ratio.has(s.zoo, s.nan):
            raise InputError("seriesUndefined")
        if first.is_zero:
            return s.S.Zero, InfiniteSum(term, index, lo, s.true)
        num, den = ratio.as_numer_denom()
        # Cross multiplication of absolute values also excludes poles.
        cond = s.Abs(den) > s.Abs(num) if num.is_number else s.Abs(num) < s.Abs(den)
        # At a zero of an independent prefactor the sequence can vanish
        # even when the ratio is outside the unit disk (including q=1).
        only_zero = cond is s.false
        zero = s.false
        if verdict is None and first.free_symbols:
            zero = s.And(s.Ne(den, 0), s.Eq(first, 0))
            cond = s.Or(cond, zero)
            if len(term.free_symbols - {index}) <= 1:
                verdict = Verdict(cond, s.false, "geometricTest")
        if cond is s.false:
            raise InputError("geometricDiverges")
        result = s.S.Zero if only_zero or ratio == 1 else s.cancel(first / (1 - ratio))
        if zero is not s.false and result != 0:
            result = s.Piecewise((0, zero), (result, True))
        return result, InfiniteSum(term, index, lo, cond, ratio, verdict)

    if verdict and verdict.domain is s.false:
        raise InputError("seriesDiverges")
    original = s.Sum(term, (index, lo, s.oo))
    if verdict and verdict.radius == 0:
        total = term.subs(index, 0) if lo == 0 else s.S.Zero
        return total, InfiniteSum(term, index, lo, verdict.domain, verdict=verdict)
    if verdict and lo >= 1 and len(term.free_symbols - {index}) == 1:
        x = next(iter(term.free_symbols - {index}))
        if term == index ** (-x):
            return s.zeta(x, lo), InfiniteSum(term, index, lo, verdict.domain, verdict=verdict)
    if verdict and lo == 1 and len(term.free_symbols - {index}) == 1:
        x = next(iter(term.free_symbols - {index}))
        if x.is_real:
            # Fourier series on a period, with jumps assigned their midpoint.
            if term == s.sin(index * x) / index:
                t = s.Mod(x, 2 * s.pi)
                closed = s.Piecewise((0, s.Eq(t, 0)), ((s.pi - t) / 2, True))
                return closed, InfiniteSum(term, index, lo, verdict.domain, verdict=verdict)
            if term == s.cos(index * x) / index:
                closed = -s.log(2 * s.Abs(s.sin(x / 2)))
                return closed, InfiniteSum(term, index, lo, verdict.domain, verdict=verdict)
    if verdict and (term.has(s.sin, s.cos) or term.has(s.log(index))):
        return original, InfiniteSum(term, index, lo, verdict.domain, verdict=verdict)
    # A bound variable is an integer even when the worksheet is in complex mode.
    n = s.Dummy(
        index.name,
        integer=True,
        **({"positive": True} if lo > 0 else {"nonnegative": True} if lo == 0 else {}),
    )
    summand = term.xreplace({index: n})
    if summand.has(s.nan, s.zoo):
        raise InputError("seriesUndefined")
    try:
        result = s.summation(summand, (n, lo, s.oo)).xreplace({n: index})
    except (NotImplementedError, ValueError, TypeError, RecursionError):
        result = s.Sum(term, (index, lo, s.oo))
    if result in (s.oo, -s.oo) or isinstance(result, s.AccumBounds):
        raise InputError("seriesDiverges")
    condition = s.true
    # SymPy often returns Piecewise((answer, condition), (original sum, True)).
    # The fallback means "unknown"; it is not an infinity in the answer.
    if isinstance(result, s.Piecewise) and len(result.args) == 2:
        (closed, when), (fallback, otherwise) = result.args
        if otherwise is s.true and fallback.has(s.Sum) and not closed.has(s.Sum):
            result, condition = closed, when
    if result.has(s.Sum):
        result = original
        condition = verdict.domain if verdict else s.true
    else:
        if s.count_ops(result) < 50:
            result = s.simplify(result)
        if verdict:
            # A formula supplied on a smaller region cannot silently be
            # extended to a boundary point merely because the sum converges.
            if condition is s.true:
                condition = verdict.domain
            elif condition != verdict.domain:
                if (
                    len(term.free_symbols - {index}) == 1
                    and next(iter(term.free_symbols - {index})).is_real
                ):
                    try:
                        if condition.as_set() != verdict.domain.as_set():
                            condition = verdict.domain
                            result = original
                    except (ValueError, TypeError, NotImplementedError):
                        verdict = None
                else:
                    if (
                        verdict.conditional is not s.false
                        and verdict.base is not None
                        and condition == s.And(s.Abs(verdict.base) <= 1, s.Ne(verdict.base, 1))
                    ):
                        pass
                    elif condition != verdict.domain:
                        result, condition = original, verdict.domain
            if verdict and result != original:
                result = restore_points(result, term, index, lo, verdict)
    return result, InfiniteSum(term, index, lo, condition, verdict=verdict)


def restore_points(result, term, index, lo, verdict):
    """Continuous extension of a power series at removable 0/0 forms."""
    c, R = verdict.center, verdict.radius
    if c is None or R is None or R == 0 or not result.free_symbols:
        return result
    x = next(iter(result.free_symbols))
    points = [c]
    if R.is_finite and x.is_real:
        points.extend([c - R, c + R])
    branches = []
    for point in points:
        if verdict.domain.subs(x, point) is not s.true:
            continue
        at = result.subs(x, point)
        if not at.has(s.nan, s.zoo, s.oo, -s.oo):
            continue
        # Limits at a convergent real endpoint follow Abel's theorem.
        side = "-" if point == c + R else "+"
        try:
            val = s.limit(result, x, point, dir=side)
        except (ValueError, NotImplementedError, ArithmeticError):
            return s.Sum(term, (index, lo, s.oo))
        if val.is_finite is not True:
            return s.Sum(term, (index, lo, s.oo))
        branches.append((val, s.Eq(x, point)))
    return s.Piecewise(*branches, (result, True)) if branches else result


def sum_cards(v, tex, complex_mode):
    """Secondary information for one infinite sum, shared by both views."""
    info = v.series
    if not info:
        return []
    term, n, lo, q = info.term, info.index, info.lower, info.ratio
    cards = []

    def add(title, latex):
        if latex and len(latex) < 900:
            cards.append({"title": title, "latex": latex})

    if info.verdict is not None:
        variable = next(iter(term.free_symbols - {n}), None)
        cards.extend(
            report(
                info.verdict,
                variable,
                v.guards,
                tex,
                complex_mode,
                [g for g in v.guards if g != info.condition],
            )
        )
    elif (
        not complex_mode
        and v.guards
        and len(term.free_symbols - {n}) == 1
        and not v.expr.has(s.Sum)
    ):
        try:
            valid = s.And(*v.guards).as_set()
            if isinstance(valid, (s.Interval, s.Union, s.FiniteSet)):
                add("realInterval" if info.geometric_criterion else "realScope", tex(valid))
        except (TypeError, ValueError, NotImplementedError, AttributeError):
            pass
    if q is not None:
        add("ratio", "q=" + tex(q))
        num, den = q.as_numer_denom()
        names = {a.name for a in term.free_symbols}
        name = next((letter for letter in "kmjN" if letter not in names), "k_1")
        k = s.Symbol(name, integer=True)
        # Unlike the infinite sum, the finite formula also holds for |q| >= 1.
        # The q=1 case must be given separately.
        neq = s.Ne(num, den)
        restrictions = [g for g in v.guards if g != info.condition]
        first = term.subs(n, lo)
        nonzero = s.Ne(den * s.denom(first), 0)
        if nonzero is not s.true:
            restrictions.append(s.Ne(den, 0) if den == s.denom(first) else nonzero)
        if neq is not s.true and neq is not s.false:
            restrictions.append(s.Ne(den, num) if num.is_number else neq)
        suffix = r",\quad " + tex(k) + r"\ge " + tex(lo)
        if restrictions:
            suffix += r",\quad " + r",\;".join(tex(g) for g in restrictions)
        partial = s.Sum(term, (n, lo, k))
        if neq is not s.false:
            add("partialSum", tex(partial) + "=" + tex(info.partial(k)) + suffix)
        if neq is not s.true:
            case = s.Eq(den, num) if num.is_number else s.Eq(num, den)
            special = first * (k - lo + 1)
            if case is s.true:
                add("partialSum", tex(partial) + "=" + tex(special) + suffix)
            elif case.lhs.is_Symbol and case.rhs.is_number:
                special = special.subs(case.lhs, case.rhs)
            if case is not s.true:
                add(
                    "ratioOne",
                    tex(case) + r"\quad\Longrightarrow\quad S_{" + tex(k) + "}=" + tex(special),
                )

        # Re-expand a rational closed form A/(b+c*x) around zero. Only show
        # a different expansion, with its own domain, for reciprocal ratios.
        if len(v.expr.free_symbols) == 1 and den.free_symbols and not num.free_symbols:
            x = next(iter(v.expr.free_symbols))
            a, b = v.expr.as_numer_denom()
            if not a.has(x) and b.is_polynomial(x) and s.degree(b, x) == 1:
                center = b.subs(x, 0)
                if center.is_zero is False:
                    base = -b.coeff(x) * x / center
                    expansion = (a / center) * s.Sum(base**n, (n, 0, s.oo))
                    add(
                        "expansionAtZero",
                        tex(v.expr) + "=" + tex(expansion) + r",\quad " + tex(s.Abs(base) < 1),
                    )

    if abs(lo) <= 1000:
        add("firstTerms", r",\quad ".join(tex(term.subs(n, lo + i)) for i in range(3)))
    return cards
