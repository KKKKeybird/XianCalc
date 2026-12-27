"""Matrix, vector, probability and elementary special functions."""

import sympy as s

from .parser import InputError

LINEAR = {
    "rref",
    "nullspace",
    "eigenvalues",
    "eigenvectors",
    "charpoly",
    "adjugate",
    "dot",
    "cross",
    "angle",
    "norm",
    "distance",
    "linsolve",
}
STATS = {
    "samplevar",
    "samplestdev",
    "covariance",
    "correlation",
    "normalpdf",
    "normalcdf",
    "binompdf",
    "binomcdf",
    "poissonpdf",
    "poissoncdf",
}
SPECIAL = {
    "conjugate": s.conjugate,
    "sign": s.sign,
    "sinc": s.sinc,
    "erf": s.erf,
    "erfc": s.erfc,
    "asinh": s.asinh,
    "acosh": s.acosh,
    "atanh": s.atanh,
    "sind": lambda x: s.sin(x * s.pi / 180),
    "cosd": lambda x: s.cos(x * s.pi / 180),
    "tand": lambda x: s.tan(x * s.pi / 180),
    "trigsimp": s.trigsimp,
    "expandtrig": s.expand_trig,
    "together": s.together,
    "cancel": s.cancel,
}


def vector(v):
    if not v.is_Matrix or min(v.shape) != 1:
        raise InputError("vectorRequired")
    return s.ImmutableMatrix(list(v))


def linear(op, params):
    m = params[0]
    if not m.is_Matrix:
        raise InputError("matrixRequired")
    if op in {"dot", "cross", "distance", "angle", "linsolve"}:
        if len(params) != 2:
            raise InputError("twoArrays")
        b = vector(params[1])
        if op == "linsolve":
            if m.rows != b.rows:
                raise InputError("matrixRows")
            if m.free_symbols or b.free_symbols:
                raise InputError("matrixValues")
            return s.linsolve((m, b), s.symbols(f"t0:{m.cols}"))
        a = vector(m)
        if len(a) != len(b):
            raise InputError("vectorLengths")
        if op == "distance":
            return (a - b).norm()
        if op == "dot":
            return a.dot(b)
        if op == "cross":
            return a.cross(b)
        if any(z.is_real is not True for z in [*a, *b]) or a.free_symbols or b.free_symbols:
            raise InputError("angleVectors")
        if a.norm() == 0 or b.norm() == 0:
            raise InputError("zeroDirection")
        return s.acos(a.dot(b) / (a.norm() * b.norm()))
    if len(params) != 1:
        raise InputError("oneMatrix")
    if op == "norm":
        return m.norm()
    if op in {"nullspace", "rref", "eigenvectors"} and m.free_symbols:
        raise InputError("matrixParameters")
    if op == "nullspace":
        return s.FiniteSet(*(s.ImmutableMatrix(v) for v in m.nullspace()))
    if op == "rref":
        return m.rref()[0]
    if not m.is_square:
        raise InputError("squareMatrix")
    if op == "adjugate":
        return m.adjugate()
    if op == "charpoly":
        return m.charpoly(s.Symbol("lambda")).as_expr()
    if m.rows > 5:
        raise InputError("eigenSize")
    if op == "eigenvalues":
        return s.Tuple(*sorted(m.eigenvals(multiple=True), key=s.default_sort_key))
    return s.Tuple(*(s.Tuple(lam, s.Tuple(*basis)) for lam, _, basis in m.eigenvects()))


def finite_reals(values):
    if any(z.is_real is not True or not z.is_number or not z.is_finite for z in values):
        raise InputError("finiteReal")


def stats(op, args, bounded_int):
    if op in {"correlation", "covariance"} and len(args) == 2:
        x, y = map(vector, args)
        if len(x) != len(y) or len(x) < 2:
            raise InputError("dataLengths")
        finite_reals([*x, *y])

        def center(v):
            return v - s.ones(len(v), 1) * (sum(v) / len(v))

        a, b = center(x), center(y)
        if op == "covariance":
            return a.dot(b) / len(a)
        if a.norm() == 0 or b.norm() == 0:
            raise InputError("constantCorrelation")
        return a.dot(b) / (a.norm() * b.norm())
    finite_reals(args)
    if op in {"samplevar", "samplestdev"} and len(args) > 1:
        avg = sum(args) / len(args)
        var = sum((x - avg) ** 2 for x in args) / (len(args) - 1)
        return var if op == "samplevar" else s.sqrt(var)
    if op in {"normalpdf", "normalcdf"} and len(args) in (1, 3):
        mu, sigma = (s.S.Zero, s.S.One) if len(args) == 1 else args[1:]
        if not sigma.is_positive:
            raise InputError("standardDeviation")
        z = (args[0] - mu) / sigma
        if op == "normalcdf":
            return (1 + s.erf(z / s.sqrt(2))) / 2
        return s.exp(-(z**2) / 2) / (sigma * s.sqrt(2 * s.pi))
    if op in {"binompdf", "binomcdf"} and len(args) == 3:
        n = bounded_int(args[0], 0, 500)
        p, k = args[1:]
        if not 0 <= p <= 1:
            raise InputError("probability")

        def mass(i):
            return s.binomial(n, i) * p**i * (1 - p) ** (n - i)

        if not k.is_Integer:
            raise InputError("integerCount")
        if op == "binompdf":
            return mass(k) if 0 <= k <= n else s.S.Zero
        if k >= n:
            return s.S.One
        return sum((mass(i) for i in range(int(k) + 1)), s.S.Zero)
    if op in {"poissonpdf", "poissoncdf"} and len(args) == 2:
        rate = args[0]
        if rate < 0:
            raise InputError("negativeMean")
        k = bounded_int(args[1], 0, 500)
        if op == "poissonpdf":
            return s.exp(-rate) * rate**k / s.factorial(k)
        return s.exp(-rate) * sum(rate**i / s.factorial(i) for i in range(k + 1))
    raise InputError("distribution")
