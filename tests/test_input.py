"""Check the same expression after text preview and evaluation."""

import pytest

from app.input import preview
from app.worksheet import Worksheet


@pytest.mark.parametrize(
    ("source", "contains"),
    [
        ("solve x^2=4 for x", "-2, 2"),
        ("sum 1/n^2 n=1..inf", r"\pi"),
        ("1e-3", r"\frac{1}{1000}"),
        ("1/2/3", r"\frac{1}{6}"),
        ("Sum[Power[x,-n],{n,1,+∞}]", r"\frac{1}{x - 1}"),
        ("求和 x^(-n)，n=1到∞", r"\frac{1}{x - 1}"),
        ("sum x^n/n from n=1 to infinity", r"\log"),
        ("lim sin(x)/x as x -> 0", "1"),
        ("求极限 x→0 sin(x)/x", "1"),
        ("d^2/dx^2 x^4", "12 x^{2}"),
        ("求导数 x^4", "4 x^{3}"),
        ("积分 x^2 从0到1", r"\frac{1}{3}"),
        ("integrate sin(x) from 0 to pi", "2"),
        ("det([1,2;3,4])", "-2"),
        ("solve x^2-5x+6=0", r"\left\{2, 3\right\}"),
        ("solve x^2 <= 4", r"[-2, 2\right]"),
        ("x²≥4", r"\cup"),
        ("(x^2-1)/(x-1)>0", r"\cup"),
        ("mean 1,2,3,4", r"\frac{5}{2}"),
        ("中位数 9,1,5,3", "4"),
        ("variance(1,2,3)", r"\frac{2}{3}"),
        ("stdev(2,4)", "1"),
        ("6 choose 2", "15"),
        ("gcd 24,36", "12"),
        ("最小公倍数 24,36", "72"),
        ("taylor sin(x) at 0 degree 5", "x^{5}"),
    ],
)
def test_preview(source, contains):
    parsed = preview(source)
    assert "latex" in parsed, parsed
    row = Worksheet().handle(
        {"items": [{"latex": parsed["latex"], "mode": "query"}], "action": "calc", "query": True}
    )["rows"][0]
    assert contains in row["exact"]


@pytest.mark.parametrize(
    "source", ["sum(", "x=", "a" * 1025, r"\href{evil}", "x<y<z", "d/dx", "__import__('os')"]
)
def test_incomplete_text(source):
    assert "error" in preview(source)
