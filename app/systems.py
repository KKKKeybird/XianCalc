"""Exact systems with substitution checks and scalar ordinary differential equations."""

import sympy as s

from .mathcore import Function, symbol, value
from .parser import InputError


def solve_problem(problem, env, tex):
    kind, rows = problem
    if kind == "ode":
        return ode(rows, env, tex)
    # A standalone system binds all letters. Do not capture previous worksheet assignments.
    local = type(env)(env.complex)
    constraints = []
    equations = []
    variables = set()
    for lhs, op, rhs in rows:
        a, b = (local.evaluate(tree) for tree in (lhs, rhs))
        for side in (a, b):
            if not isinstance(side.expr, s.Expr) or side.expr.is_Matrix:
                raise InputError("scalarRelation")
            constraints.extend(side.guards)
            variables.update(side.expr.free_symbols)
        if kind == "chain":
            constraints.append(
                {"<": s.Lt, ">": s.Gt, "<=": s.Le, ">=": s.Ge, "!=": s.Ne}[op](a.expr, b.expr)
            )
        else:
            equations.append(a.expr - b.expr)
    variables.update(*(g.free_symbols for g in constraints))
    xs = sorted(variables, key=s.default_sort_key)
    if kind == "chain":
        if env.complex or len(xs) != 1:
            raise InputError("chainVariable")
        if any(g.has(s.sin, s.cos, s.tan, s.cot, s.csc, s.sec) for g in constraints):
            raise InputError("periodic")
        solutions = s.And(*constraints).as_set().intersect(s.S.Reals)
        return tex(xs[0]) + r"\in " + tex(solutions), solutions, [], ""
    if not 1 <= len(xs) <= 8:
        raise InputError("systemSize")
    polys = [s.together(f).as_numer_denom()[0] for f in equations]
    if not all(p.is_polynomial(*xs) for p in polys):
        raise InputError("systemType")
    linear = all(s.Poly(p, *xs).total_degree() <= 1 for p in polys)
    cards = []
    if linear:
        A, b = s.linear_eq_to_matrix(polys, xs)
        candidates = s.linsolve((A, b), xs)
        cards = [
            ("coefficients", A),
            ("coefficientRank", s.Integer(A.rank())),
            ("augmentedRref", A.row_join(b).rref()[0]),
        ]
    else:
        if len(xs) > 4 or any(s.Poly(p, *xs).total_degree() > 6 for p in polys):
            raise InputError("nonlinearSize")
        try:
            candidates = s.solve_poly_system(polys, *xs, strict=True) or []
        except (NotImplementedError, s.polys.polyerrors.UnsolvableFactorError):
            raise InputError("polynomialSystem") from None
    verified = []
    free = set()
    for candidate in candidates:
        mapping = dict(zip(xs, candidate))
        if not env.complex:
            if any(z.is_real is False for z in candidate):
                continue
            if any(z.is_real is not True for z in candidate):
                raise InputError("realSolutions")
        remaining = [s.simplify(g.xreplace(mapping)) for g in constraints]
        if s.false in remaining:
            continue
        if any(g is not s.true for g in remaining):
            raise InputError("parameterDomain")
        if any(s.simplify(f.xreplace(mapping)).equals(0) is not True for f in equations):
            raise InputError("candidateCheck")
        verified.append(s.Tuple(*candidate))
        free.update(*(z.free_symbols for z in candidate))
    solutions = s.FiniteSet(*verified)
    note = ""
    if free:
        note = (
            "freeComplex" if env.complex else "freeReal",
            ", ".join(sorted(map(str, free))),
        )
    return tex(s.Tuple(*xs)) + r"\in " + tex(solutions), solutions, cards, note


def ode(rows, env, tex):
    local = type(env)(env.complex)
    x = symbol("x", env.complex)
    y = s.Function("y")(x)
    local.functions["y"] = Function(x, value(y))

    def read(tree):
        v = local.evaluate(tree)
        if v.guards or v.expr.has(s.zoo, s.nan) or v.expr.free_symbols - {x}:
            raise InputError("odeParameters")
        return v.expr

    lhs, _, rhs = rows[0]
    eq = read(lhs) - read(rhs)
    order = s.ode_order(eq, y)
    if not 1 <= order <= 4 or any(f != y for f in eq.atoms(s.core.function.AppliedUndef)):
        raise InputError("odeOrder")
    ics = {}
    initial = []
    for lhs, _, rhs in rows[1:]:
        if lhs[0] != "call" or lhs[1] != "y" or lhs[2] >= order:
            raise InputError("initialSyntax")
        point = read(lhs[3])
        target = read(rhs)
        if not point.is_number or not target.is_number:
            raise InputError("initialConstants")
        key = y.diff(x, lhs[2]).subs(x, point)
        if key in ics:
            raise InputError("initialDuplicate")
        ics[key] = target
        initial.append((lhs[2], point, target))
    try:
        sol = s.dsolve(eq, y, ics=ics or None)
    except (NotImplementedError, ValueError):
        raise InputError("odeFailure") from None
    if not isinstance(sol, s.Equality) or sol.lhs != y or sol.rhs.has(y, s.Order, s.Integral):
        raise InputError("odeExplicit")
    residual = s.simplify(eq.subs(y, sol.rhs).doit())
    if residual != 0 or any(
        s.simplify(sol.rhs.diff(x, k).subs(x, point) - v) != 0 for k, point, v in initial
    ):
        raise InputError("odeCheck")
    return (
        tex(sol),
        sol,
        [("residual", residual)],
        "odeNote",
    )
