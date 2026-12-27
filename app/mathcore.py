"""Translate our AST to SymPy; carry restrictions through simplification."""

from dataclasses import dataclass
from functools import lru_cache

import sympy as s

from . import calculus as calc
from . import operators as ops
from .parser import InputError, is_variable
from .sums import InfiniteSum, index_conditions, infinite_sum

CONSTANTS = {"e": s.E, "i": s.I, "pi": s.pi, "oo": s.oo}
FUNCTION = {
    name: getattr(s, name)
    for name in "sin cos tan asin acos atan sinh cosh tanh sec cot csc exp sqrt log floor factor expand simplify factorial re im arg".split()
}
FUNCTION.update(abs=s.Abs, ln=s.log, ceil=s.ceiling)
MATRIX_OPS = {
    "det": lambda m: m.det(),
    "inv": lambda m: m.inv(),
    "rank": lambda m: s.Integer(m.rank()),
    "trace": lambda m: m.trace(),
    "transpose": lambda m: m.T,
}
MAX_COST = 500


@lru_cache(maxsize=512)
def symbol(name, complex_mode=False):
    if not is_variable(name):
        raise InputError("请使用单个字母作为变量，e 和 i 为常量")
    return s.Symbol(name) if complex_mode else s.Symbol(name, real=True)


def bounded_int(x, lower=0, upper=30):
    if not x.is_Integer or not lower <= x <= upper:
        raise InputError(f"请输入 {lower} 到 {upper} 之间的整数")
    return int(x)


def unbound_infinity(expr):
    """An unevaluated sum can contain infinity in its limits without diverging."""
    if not expr.has(s.oo, -s.oo):
        return False
    if expr in (s.oo, -s.oo):
        return True
    if isinstance(expr, s.Sum):
        return unbound_infinity(expr.function)
    return any(unbound_infinity(arg) for arg in expr.args)


def check(expr):
    if expr.has(s.zoo, s.nan):
        raise InputError("在此处未定义")
    if not isinstance(expr, s.Set) and expr not in (s.oo, -s.oo) and unbound_infinity(expr):
        raise InputError("结果含无穷量，请检查是否收敛")
    if any(abs(int(v)).bit_length() > 8192 for v in expr.atoms(s.Integer)):
        raise InputError("精确结果过大，请减小参数")
    if sum(1 for _ in s.preorder_traversal(expr)) > MAX_COST * 3:
        raise InputError("表达式过于复杂，请拆分计算")
    return expr


@dataclass(frozen=True)
class Value:
    expr: s.Basic
    guards: tuple = ()
    constant: bool = False
    series: InfiniteSum | None = None

    def replace(self, x, new):
        return value(self.expr.subs(x, new), [g.subs(x, new) for g in self.guards], self.constant)


@dataclass(frozen=True)
class Function:
    var: s.Symbol
    value: Value


def value(expr, guards=(), constant=False, series=None):
    guards = tuple(dict.fromkeys(g for g in guards if g is not s.true))
    if any(g is s.false for g in guards):
        raise InputError("在此处未定义，超出原式定义域")
    if len(guards) > 64:
        raise InputError("条件过多，请拆分计算")
    if isinstance(expr, s.MatrixBase):
        expr = s.ImmutableMatrix(expr)
    return Value(check(expr), guards, constant, series)


def simplified(v):
    e = v.expr
    if (
        v.series
        or isinstance(e, s.Tuple)
        or e.is_Matrix
        or isinstance(e, s.Set)
        or e.has(s.Order)
        or e.is_Atom
    ):
        return v
    if e.is_rational_function() and e.free_symbols and s.denom(e) != 1:
        e = s.cancel(e)
    elif (
        s.count_ops(e) <= 45
        and not e.has(s.Integral, s.Sum, s.Product, s.Limit)
        and not e.is_polynomial()
    ):
        e = s.simplify(e)
    return value(e, v.guards, v.constant)


def root_set(v, x, complex_mode):
    domain = s.S.Complexes if complex_mode else s.S.Reals
    roots = s.solveset(v.expr, x, domain)
    for g in v.guards:
        if x not in g.free_symbols:
            continue
        if isinstance(g, s.Unequality):
            roots -= s.solveset(g.lhs - g.rhs, x, domain)
        elif not complex_mode and g.free_symbols == {x}:
            roots = roots.intersect(g.as_set())
        else:
            roots = s.ConditionSet(x, g, roots)
    return roots


def variable_of(node, complex_mode):
    if node[0] != "symbol":
        raise InputError("请指定一个变量")
    return symbol(node[1], complex_mode)


class Environment:
    def __init__(self, complex_mode=False, digits=12):
        self.digits = digits
        self.complex = complex_mode
        self.names = {}
        self.functions = {}

    def copy(self):
        other = Environment(self.complex, self.digits)
        other.names = self.names.copy()
        other.functions = self.functions.copy()
        return other

    def evaluate(self, node, locals_=frozenset()):
        op, *args = node
        if op == "number":
            return Value(s.Rational(args[0]))
        if op == "symbol":
            name = args[0]
            if name in CONSTANTS:
                return Value(CONSTANTS[name])
            if name not in locals_ and name in self.names:
                return self.names[name]
            return Value(symbol(name, self.complex))
        if op == "matrix":
            entries = [[self.evaluate(e, locals_) for e in row] for row in args[0]]
            return value(
                s.ImmutableMatrix([[e.expr for e in row] for row in entries]),
                [g for row in entries for e in row for g in e.guards],
            )
        if op == "call":
            name, n, arg = args
            f = self.functions.get(name)
            if not f or n > 12:
                raise InputError("请先定义函数，导数阶数上限为 12")
            a = self.evaluate(arg, locals_)
            v = f.value
            if n:
                v = value(s.diff(v.expr, f.var, n), v.guards)
            v = v.replace(f.var, a.expr)
            return value(v.expr, v.guards + a.guards)
        if op in calc.VECTOR:
            if len(args) < 2:
                raise InputError("请在表达式后列出坐标，例如 grad(x*y,x,y)")
            xs = [variable_of(a, self.complex) for a in args[1:]]
            body = self.evaluate(args[0], locals_ | {x.name for x in xs})
            return value(calc.multivariate(op, body.expr, xs), body.guards)
        if op == "resultant" and len(args) == 3:
            x = variable_of(args[2], self.complex)
            a, b = [self.evaluate(t, locals_ | {x.name}) for t in args[:2]]
            return value(s.resultant(a.expr, b.expr, x), a.guards + b.guards)
        if op in ("diff", "int", "sum", "prod", "limit", "solve", "series") or op in calc.SCALAR:
            if len(args) < 2:
                raise InputError("请指定表达式和变量，例如 diff(x^2,x)")
            x = variable_of(args[1], self.complex)
            body = self.evaluate(args[0], locals_ | {x.name})
            if op in ("laplace", "invlaplace") and len(args) == 3:
                y = variable_of(args[2], self.complex)
                if (
                    x == y
                    or body.expr.has(y)
                    or any(
                        op == "laplace" or not isinstance(g, s.Unequality) or g.free_symbols != {x}
                        for g in body.guards
                    )
                ):
                    raise InputError("请选取独立的变换变量，并检查原式定义域")
                if op == "laplace":
                    transform, abscissa, condition = s.laplace_transform(body.expr, x, y)
                    if transform.has(s.LaplaceTransform):
                        raise InputError("未求出拉普拉斯变换")
                    real = s.re(y)
                    return value(transform, [real > abscissa, condition])
                result = s.inverse_laplace_transform(body.expr, x, y)
                if result.has(s.InverseLaplaceTransform):
                    raise InputError("未求出逆拉普拉斯变换")
                return value(result, [y > 0] if y.is_real else [])
            extras = [self.evaluate(a, locals_) for a in args[2:]]
            params = [a.expr for a in extras]
            rest = [g for a in extras for g in a.guards]
            guards = list(body.guards)
            outside = [g for g in guards if x not in g.free_symbols]
            expr = body.expr
            if op == "diff" and len(params) <= 1:
                n = bounded_int(params[0], 1, 12) if params else 1
                return value(s.diff(expr, x, n), guards + rest)
            if op == "int" and not params:
                return value(s.integrate(expr, x), guards, True)
            if op in ("int", "sum", "prod") and len(params) == 2:
                if any(x in p.free_symbols for p in params):
                    raise InputError("上下限不能含有当前积分或求和变量")
                if op == "int":
                    expr = simplified(body).expr
                    result = calc.integrate_checked(body, expr, x, *params)
                else:
                    is_series = op == "sum" and params[1] is s.oo
                    outside = index_conditions(guards, x, *params)
                    if is_series:
                        result, info = infinite_sum(expr, x, params[0])
                        if info.ratio is not None:
                            _, den = info.ratio.as_numer_denom()
                            outside = [g for g in outside if g != s.Ne(den, 0)]
                        return value(result, [info.condition, *outside, *rest], series=info)
                    result = (s.summation if op == "sum" else s.product)(expr, (x, *params))
                if result in (s.oo, -s.oo):
                    raise InputError("结果发散")
                return value(result, outside + rest)
            if op in ("limit", "leftlim", "rightlim") and len(params) == 1:
                side = {"leftlim": "-", "rightlim": "+"}.get(op)
                return value(calc.limit_at(body, x, params[0], side), outside + rest)
            if op in ("nsolve", "nint"):
                if self.complex:
                    raise InputError("数值求根和积分请使用实数模式")
                return value(calc.numeric(body, x, params, op, self.digits), outside + rest)
            if op in ("domain", "range", "critical", "minimize", "maximize") and len(params) in (
                0,
                2,
            ):
                if self.complex or any(
                    p.is_extended_real is not True or not p.is_number for p in params
                ):
                    raise InputError("请使用实数模式和实数区间")
                interval = s.Interval(*params) if params else s.S.Reals
                if interval is s.S.EmptySet:
                    raise InputError("区间下限不能大于上限")
                result = (
                    calc.real_domain(body, x, interval)
                    if op == "domain"
                    else calc.extrema(body, x, interval, op)
                )
                return value(result, rest)
            if op == "apart" and not params:
                return value(s.apart(expr, x), guards)
            if op == "discriminant" and not params and expr.is_polynomial(x):
                return value(s.discriminant(expr, x), guards)
            if op == "solve" and not params:
                return value(root_set(body, x, self.complex), outside)
            if op == "series" and len(params) == 2:
                return value(
                    s.series(expr, x, params[0], bounded_int(params[1], 1, 20)), outside + rest
                )
            raise InputError("请检查参数个数，可在帮助中查看示例")

        vals = [self.evaluate(a, locals_) for a in args]
        numbers = [v.expr for v in vals]
        guards = [g for v in vals for g in v.guards]
        a = numbers[0]
        if any(isinstance(z, s.Set) for z in numbers):
            raise InputError("解集不能直接参与算术运算")
        if op in ops.LINEAR:
            result = ops.linear(op, numbers)
        elif op in ops.STATS:
            result = ops.stats(op, numbers, bounded_int)
        elif op in ops.SPECIAL and len(args) == 1:
            if not self.complex and op == "acosh":
                guards.append(a >= 1)
            if not self.complex and op == "atanh":
                guards.append(s.Abs(a) < 1)
            if op == "tand":
                guards.append(s.Ne(s.cos(a * s.pi / 180), 0))
            result = ops.SPECIAL[op](a)
        elif op in ("Gamma", "zeta") and len(args) == 1:
            if a.is_Integer:
                bounded_int(a, -500, 500)
            if op == "zeta":
                guards.append(s.Ne(a, 1))
                result = s.zeta(a)
            else:
                result = s.gamma(a)
        elif op in ("besselj", "bessely", "betaFn") and len(args) == 2:
            result = {"besselj": s.besselj, "bessely": s.bessely, "betaFn": s.beta}[op](*numbers)
        elif op == "modulus" and len(args) == 2:
            guards.append(s.Ne(numbers[1], 0))
            result = s.Mod(*numbers)
        elif op == "permutations" and len(args) == 2:
            result = s.ff(bounded_int(a, 0, 1000), bounded_int(numbers[1], 0, 1000))
        elif op in ("mean", "median", "variance", "stdev"):
            if any(
                not z.is_number or z.is_real is not True or z.is_finite is not True for z in numbers
            ):
                raise InputError("统计量请使用逗号分隔的有限实数")
            if op == "median":
                ordered = sorted(numbers)
                middle = len(ordered) // 2
                result = (ordered[middle] + ordered[(len(ordered) - 1) // 2]) / 2
            else:
                result = sum(numbers) / len(numbers)
                if op != "mean":
                    result = sum((z - result) ** 2 for z in numbers) / len(numbers)
                    if op == "stdev":
                        result = s.sqrt(result)
        elif op in ("gcd", "lcm"):
            import math

            if any(not z.is_Integer for z in numbers):
                raise InputError("请输入以逗号分隔的整数")
            result = s.Integer((math.gcd if op == "gcd" else math.lcm)(*map(int, numbers)))
        elif op == "binomial" and len(numbers) == 2:
            result = s.binomial(bounded_int(a, 0, 4096), bounded_int(numbers[1], 0, 4096))
        elif op in {"+", "-", "*", "/", "^", "root"}:
            b = numbers[1]
            if op == "+":
                result = a + b
            elif op == "-":
                result = a - b
            elif op == "*":
                result = a * b
            elif op == "/":
                if b.is_Matrix:
                    raise InputError("矩阵请使用 inv 求逆")
                guards.append(s.Ne(b, 0))
                result = a / b
            elif op == "root":
                degree = bounded_int(b, 1, 100)
                if degree % 2 and not self.complex:
                    result = s.real_root(a, degree)
                else:
                    if not self.complex:
                        guards.append(s.Ge(a, 0))
                    result = s.root(a, degree)
            else:
                if b.is_number and (b.is_finite is not True or abs(complex(b.evalf())) > 4096):
                    raise InputError("指数过大或不是有限数")
                if a.is_Matrix:
                    bounded_int(b, -20, 20)
                elif b.is_negative:
                    guards.append(s.Ne(a, 0))
                elif a.is_zero and b.is_zero:
                    raise InputError("0 的 0 次方未定义")
                if not self.complex and b.is_Rational and b.q % 2 == 0:
                    guards.append(s.Ge(a, 0))
                if b.is_Integer and b.is_positive and a.is_Add and len(a.args) > 1:
                    from math import comb

                    # A CAS can allocate millions of terms before a worker timeout fires.
                    if comb(int(b) + len(a.args) - 1, len(a.args) - 1) > 25000:
                        raise InputError("展开项过多，请减小多项式次数")
                result = a**b
        elif op == "neg":
            result = -a
        elif op in MATRIX_OPS and len(numbers) == 1 and a.is_Matrix:
            if op == "inv":
                guards.append(s.Ne(a.det(), 0))
            result = MATRIX_OPS[op](a)
        elif op in FUNCTION and (len(numbers) == 1 or (op == "log" and len(numbers) == 2)):
            if op == "factorial" and a.is_number:
                bounded_int(a, 0, 1000)
            if not self.complex and a.is_extended_real is not False:
                if op == "sqrt":
                    guards.append(s.Ge(a, 0))
                if op in ("log", "ln"):
                    guards.append(s.Gt(a, 0))
                    if len(numbers) == 2:
                        guards.extend([s.Gt(numbers[1], 0), s.Ne(numbers[1], 1)])
                if op in ("asin", "acos"):
                    guards.extend([s.Ge(a, -1), s.Le(a, 1)])
                if op in ("tan", "sec"):
                    guards.append(s.Ne(s.cos(a), 0))
                if op in ("cot", "csc"):
                    guards.append(s.Ne(s.sin(a), 0))
            result = FUNCTION[op](*numbers)
        else:
            raise InputError("运算不适用于这些参数，请检查类型和个数")
        return value(result, guards)
