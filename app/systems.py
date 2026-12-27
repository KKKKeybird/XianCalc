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
                raise InputError("请输入标量关系式")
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
            raise InputError("连写不等式仅支持一个实变量")
        if any(g.has(s.sin, s.cos, s.tan, s.cot, s.csc, s.sec) for g in constraints):
            raise InputError("暂不支持周期不等式")
        solutions = s.And(*constraints).as_set().intersect(s.S.Reals)
        return tex(xs[0]) + r"\in " + tex(solutions), solutions, [], ""
    if not 1 <= len(xs) <= 8:
        raise InputError("方程组需包含 1 至 8 个未知数")
    polys = [s.together(f).as_numer_denom()[0] for f in equations]
    if not all(p.is_polynomial(*xs) for p in polys):
        raise InputError("目前支持线性方程组和有限解的多项式、有理方程组")
    linear = all(s.Poly(p, *xs).total_degree() <= 1 for p in polys)
    cards = []
    if linear:
        A, b = s.linear_eq_to_matrix(polys, xs)
        candidates = s.linsolve((A, b), xs)
        cards = [
            ("系数矩阵", A),
            ("系数矩阵的秩", s.Integer(A.rank())),
            ("增广矩阵的行最简形", A.row_join(b).rref()[0]),
        ]
    else:
        if len(xs) > 4 or any(s.Poly(p, *xs).total_degree() > 6 for p in polys):
            raise InputError("非线性方程组最多四个变量，总次数上限为 6")
        try:
            candidates = s.solve_poly_system(polys, *xs, strict=True) or []
        except (NotImplementedError, s.polys.polyerrors.UnsolvableFactorError):
            raise InputError("暂时无法完整求出这组多项式的解") from None
    verified = []
    free = set()
    for candidate in candidates:
        mapping = dict(zip(xs, candidate))
        if not env.complex:
            if any(z.is_real is False for z in candidate):
                continue
            if any(z.is_real is not True for z in candidate):
                raise InputError("无法确定部分解是否为实数")
        remaining = [s.simplify(g.xreplace(mapping)) for g in constraints]
        if s.false in remaining:
            continue
        if any(g is not s.true for g in remaining):
            raise InputError("参数解含额外定义域限制，请进一步限定变量")
        if any(s.simplify(f.xreplace(mapping)).equals(0) is not True for f in equations):
            raise InputError("候选解未能通过原式检验")
        verified.append(s.Tuple(*candidate))
        free.update(*(z.free_symbols for z in candidate))
    solutions = s.FiniteSet(*verified)
    note = ""
    if free:
        note = (
            "自由变量 "
            + ", ".join(sorted(map(str, free)))
            + (" 取任意复数" if env.complex else " 取任意实数")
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
            raise InputError("微分方程暂限无额外参数或定义域限制的 y(x)")
        return v.expr

    lhs, _, rhs = rows[0]
    eq = read(lhs) - read(rhs)
    order = s.ode_order(eq, y)
    if not 1 <= order <= 4 or any(f != y for f in eq.atoms(s.core.function.AppliedUndef)):
        raise InputError("请用 y(x) 和一至四阶导数表示常微分方程")
    ics = {}
    initial = []
    for lhs, _, rhs in rows[1:]:
        if lhs[0] != "call" or lhs[1] != "y" or lhs[2] >= order:
            raise InputError("初值请写成 y(0)=1 或 y'(0)=0")
        point = read(lhs[3])
        target = read(rhs)
        if not point.is_number or not target.is_number:
            raise InputError("初始点和初值需要常数")
        key = y.diff(x, lhs[2]).subs(x, point)
        if key in ics:
            raise InputError("初值重复")
        ics[key] = target
        initial.append((lhs[2], point, target))
    try:
        sol = s.dsolve(eq, y, ics=ics or None)
    except (NotImplementedError, ValueError):
        raise InputError("未能求解该微分方程，请检查方程及初值") from None
    if not isinstance(sol, s.Equality) or sol.lhs != y or sol.rhs.has(y, s.Order, s.Integral):
        raise InputError("暂未得到可验证的显式解")
    residual = s.simplify(eq.subs(y, sol.rhs).doit())
    if residual != 0 or any(
        s.simplify(sol.rhs.diff(x, k).subs(x, point) - v) != 0 for k, point, v in initial
    ):
        raise InputError("解未通过原方程或初值检验")
    return (
        tex(sol),
        sol,
        [("代回原方程的残差", residual)],
        "已代回检验，解在原方程与表达式均有定义的区间上成立，可能另有特解",
    )
