"""Check parsed, displayed and substituted results, not only SymPy calls."""

import pytest
import sympy as s

from app.input import preview
from app.worksheet import Worksheet


def run(source, complex_mode=False, digits=12):
    parsed = preview(source)
    assert "latex" in parsed, parsed
    req = {
        "query": True,
        "items": [{"latex": parsed["latex"], "mode": "query"}],
        "digits": digits,
        "domain": "complex" if complex_mode else "real",
    }
    w = Worksheet()
    row = w.handle({**req, "action": "calc"})["rows"][0]
    return w, row, req


def answer(source, **kwargs):
    w, row, _ = run(source, **kwargs)
    assert "error" not in row, row
    return w.entries[0].answer.expr


def details(source):
    w, row, req = run(source)
    assert "error" not in row, row
    return {c["title"]: c.get("latex") for c in w.handle({**req, "action": "details"})["cards"]}


x, y, z = s.symbols("x y z", real=True)


@pytest.mark.parametrize(
    ("source", "result"),
    [
        ("solve x+y=3 and x-y=1", s.FiniteSet((2, 1))),
        ("解方程组 2x+3y=8，x-y=4", s.FiniteSet((4, 0))),
        ("x+y=2,2x+2y=4", s.FiniteSet((2 - y, y))),
        ("x+y=2,2x+2y=3", s.S.EmptySet),
        ("x^2+y^2=5,x-y=1", s.FiniteSet((2, 1), (-1, -2))),
        ("x/y=1,x=0", s.S.EmptySet),
        ("x^2=-1,y=0", s.S.EmptySet),
        ("-1<2x+1<=5", s.Interval.Lopen(-1, 2)),
        ("-1<x/x<2", s.S.Reals - s.FiniteSet(0)),
        ("diff(diff(x^2*y,x),y)", 2 * x),
        ("partial(x^2*y,x,y)", 2 * x),
        ("grad(x*y,x,y)", s.Matrix([y, x])),
        ("jacobian([x*y,x+y],x,y)", s.Matrix([[y, x], [1, 1]])),
        ("hessian(x^2+3*x*y,x,y)", s.Matrix([[2, 3], [3, 0]])),
        ("divergence([x,y,z],x,y,z)", 3),
        ("curl([-y,x,0],x,y,z)", s.Matrix([0, 0, 2])),
        ("laplacian(x^2+y^2,x,y)", 4),
        ("dot([1,2],[3,4])", 11),
        ("cross([1,0,0],[0,1,0])", s.Matrix([0, 0, 1])),
        ("distance([0,0],[3,4])", 5),
        ("norm([3,4])", 5),
        ("angle([0,1],[1,0])", s.pi / 2),
        ("linsolve([1,1;1,-1],[3,1])", s.FiniteSet((2, 1))),
        ("rref([1,2;2,4])", s.Matrix([[1, 2], [0, 0]])),
        ("特征值 [1,1;0,1]", s.Tuple(1, 1)),
        ("eigenvalues([0,-1;1,0])", s.Tuple(-s.I, s.I)),
        ("adjugate([1,2;3,4])", s.Matrix([[4, -2], [-3, 1]])),
        ("domain((x^2-1)/(x-1),x)", s.S.Reals - s.FiniteSet(1)),
        ("domain floor(x)", s.S.Reals),
        ("range of x^2", s.Interval(0, s.oo)),
        ("range((x^2-1)/(x-1),x)", s.S.Reals - s.FiniteSet(2)),
        ("maximize x*(1-x) from 0 to 1", s.Tuple(s.Rational(1, 4), s.FiniteSet(s.S.Half))),
        ("minimize (x-2)^2+3", s.Tuple(3, s.FiniteSet(2))),
        ("critical(x^2,x)", s.FiniteSet(0)),
        ("int(1/sqrt(x),x,0,1)", 2),
        ("int(1/sqrt(abs(x)),x,-1,1)", 4),
        ("int(log(x),x,0,1)", -1),
        ("int(exp(-x^2),x,-oo,oo)", s.sqrt(s.pi)),
        ("int(int(x*y,y,0,x),x,0,1)", s.Rational(1, 8)),
        ("lim 1/x as x -> 0+", s.oo),
        (r"\lim_{x\to 0^{-}}\frac1x", -s.oo),
        ("rightlim(sqrt(x),x,0)", 0),
        ("discriminant(x^2+3x+2,x)", 1),
        ("resultant(x^2-1,x-1,x)", 0),
        ("binomcdf(3,1/2,1)", s.S.Half),
        ("binompdf(3,1/2,2)", s.Rational(3, 8)),
        ("normalcdf(0)", s.S.Half),
        ("normalpdf(0)", 1 / s.sqrt(2 * s.pi)),
        ("poissonpdf(2,3)", s.Rational(4, 3) * s.exp(-2)),
        ("poissoncdf(1,1)", 2 / s.E),
        ("samplevar(1,2,3)", 1),
        ("samplestdev(1,2,3)", 1),
        ("covariance([1,2,3],[2,4,6])", s.Rational(4, 3)),
        ("correlation([1,2,3],[3,2,1])", -1),
        ("Gamma(1/2)", s.sqrt(s.pi)),
        ("zeta(2)", s.pi**2 / 6),
        ("sin(30°)", s.S.Half),
        ("sind(30)", s.S.Half),
        ("conjugate(1+2i)", 1 - 2 * s.I),
        ("permutations(5,2)", 20),
        ("modulus(23,7)", 2),
    ],
)
def test_exact(source, result):
    assert answer(source) == result


@pytest.mark.parametrize(
    "source",
    [
        "limit(sin(1/x),x,0)",
        "leftlim(sqrt(x),x,0)",
        "int(1/x,x,-oo,oo)",
        "int(log(x),x,-1,1)",
        "nsolve(1/x,x,1)",
        "nsolve(exp(-x),x,1)",
        "nint(1/x,x,-1,1)",
        "minimize exp(x)",
        "maximize x^2",
        "normalcdf(0,1,0)",
        "binompdf(2,2,1)",
        "correlation([1,1],[1,2])",
        "samplevar(1)",
        "eigenvalues([1,2,3])",
        "angle([0,0],[1,1])",
        "curl([x,y],x,y)",
        "grad(x,x,x)",
        "y'+y=0,y(0)=2,y(0)=3",
        "tand(90)",
        "zeta(1)",
    ],
)
def test_invalid_or_divergent(source):
    assert "error" in run(source)[1]


def test_system_and_initial_conditions():
    assert answer("x^2=-1,y=0", complex_mode=True) == s.FiniteSet((-s.I, 0), (s.I, 0))
    assert "增广矩阵的行最简形" in details("x+y=2,x-y=0")
    assert answer("y''+y=0,y(0)=1,y'(0)=0").rhs == s.cos(x)
    assert answer("y'(x)+y(x)=0,y(0)=2").rhs == 2 * s.exp(-x)
    assert "代回原方程的残差" in details("y''+y=0")


def test_matrix_and_function_analysis():
    A = s.ImmutableMatrix([[1, 1], [0, 1]])
    for lam, basis in answer("eigenvectors([1,1;0,1])"):
        assert all(A * v == lam * v for v in basis)
    assert all(
        s.Matrix([[1, 2], [2, 4]]) * v == s.zeros(2, 1) for v in answer("nullspace([1,2;2,4])")
    )
    assert "特征值（含重数）" in details("[1,2;3,4]")
    assert "海森矩阵" in details("x*y+x^2")
    assert "实数值域" in details("x^2")
    assert "无穷远渐近线" in details("x/(x-1)")
    assert s.simplify(answer("partial fractions 1/(x^2-1)") - 1 / (x * x - 1)) == 0
    assert answer("maximize x(1-x)e^x")[1] == s.FiniteSet((s.sqrt(5) - 1) / 2)


def test_numerical_verification_and_transform_conditions():
    z = answer("nsolve(cos(x)=x,x,1)", digits=35)
    assert abs(s.cos(z) - z) < 1e-33
    assert "0.739085" in details("cos(x)=x")["找到的数值根（非穷举）"]
    assert run("nint(sin(cos(x)),x,0,1)")[1]["exact"].startswith(r"\approx 0.738642998")
    assert run("integrate sin(cos x) from x=0 to 1")[1]["approx"].startswith("0.738642998")
    assert "s > 0" in run("laplace(sin(t),t,s)")[1]["guards"]
    assert "t > 0" in run("invlaplace(1/(s+1),s,t)")[1]["guards"]


@pytest.mark.parametrize(
    ("source", "result"),
    [
        ("D[Sin[x]^2,{x,2}]", 2 * s.cos(2 * x)),
        ("Limit[Sin[x]/x,x->0]", 1),
        ("Integrate[x*y,{x,0,1},{y,0,x}]", s.Rational(1, 8)),
        ("Solve[{x+y==3,x-y==1},{x,y}]", s.FiniteSet((2, 1))),
        ("Solve[x^2==4,x]", s.FiniteSet(-2, 2)),
        ("Eigenvalues[{{1,2},{2,1}}]", s.Tuple(-1, 3)),
        ("Det[{{1,2},{3,4}}]", -2),
        ("Log[2,8]", 3),
        ("Grad[x^2+y^2,{x,y}]", s.Matrix([2 * x, 2 * y])),
        ("Mean[{1,2,3}]", 2),
        ("Variance[{1,2,3}]", 1),
        ("Sum[Power[x,-n],{n,1,+∞}]", 1 / (x - 1)),
        ("Product[k,{k,1,5}]", 120),
        ("D[Sin[x*y],x,y]", s.cos(x * y) - x * y * s.sin(x * y)),
    ],
)
def test_square_brackets(source, result):
    assert answer(source) == result


@pytest.mark.parametrize(
    "source", ["Unknown[1]", "Integrate[x,{x,0,1}", "Solve[{x+y==1,x-y==2},{x}]"]
)
def test_bracket_errors(source):
    assert "error" in preview(source)
