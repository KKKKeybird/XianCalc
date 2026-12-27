import pytest
import sympy as s

from app.mathcore import Environment
from app.worksheet import Worksheet, evaluate_line

EXAMPLE = r"\sum_{n=1}^{+\infty}x^{-n}"


def calculate(*lines, domain="real"):
    return Worksheet().handle(
        {
            "action": "calc",
            "domain": domain,
            "items": [{"latex": line} if isinstance(line, str) else line for line in lines],
        }
    )["rows"]


@pytest.mark.parametrize(
    "latex",
    [
        EXAMPLE,
        r"\sum_{n=1}^{+∞}x^{-n}",
        r"\sum_{n=1}^\infty \frac{1}{x^n}",
        r"\sum^{\infty}_{n=1}\left(\frac{1}{x}\right)^n",
        "sum(x^(-n),n,1,oo)",
        "∑_(n=1)^∞ x^(-n)",
    ],
)
@pytest.mark.parametrize("domain", ["real", "complex"])
def test_reciprocal_geometric(latex, domain):
    row = calculate(latex, domain=domain)[0]
    assert row["exact"] == r"\frac{1}{x - 1}"
    assert row["guards"] == r"\left|{x}\right| > 1"
    assert row["convergence"] and "note" not in row


def test_report_and_partial_sum():
    w = Worksheet()
    request = {"items": [{"latex": EXAMPLE, "mode": "query"}]}
    cards = w.handle({**request, "action": "details"})["cards"]
    data = {c["title"]: c.get("latex", c.get("text")) for c in cards}
    assert "x^{- k}" in data["部分和"] and r"x \neq 0" in data["部分和"]
    assert "S_{k}=k" in data["公比为 1"]
    assert r"\cup" in data["实数收敛区间"]
    assert "< 1" in data["闭式在零点的展开"]
    v = w.entries[0].answer
    x = w.entries[0].var
    for k in [1, 2, 5, 8]:
        for point in [-2, -1, s.Rational(1, 2), 3]:
            actual = v.series.partial(s.Integer(k)).subs(x, point)
            assert actual == sum(
                s.Integer(point) ** -j if isinstance(point, int) else point**-j
                for j in range(1, k + 1)
            )


def test_conditions_apply_to_plot_evaluation_and_solutions():
    w = Worksheet()
    lines = [
        "n=5",
        "f(x)=" + EXAMPLE,
        "f(2)",
        "f(-2)",
        "f(0)",
        "f(1)",
        "f(-1)",
        "f(1/2)",
        {"latex": "f(x)=-1", "mode": "equation"},
    ]
    request = {"items": [{"latex": line} if isinstance(line, str) else line for line in lines]}
    rows = w.handle({**request, "action": "calc"})["rows"]
    assert rows[2]["exact"] == "1" and rows[3]["exact"] == r"- \frac{1}{3}"
    assert all("error" in r for r in rows[4:8])
    assert rows[8]["note"] == "当前数域无解"
    ys = w.handle(
        {**request, "action": "plot", "indices": [1], "left": -2, "right": 2, "count": 200}
    )["curves"][0]["values"]
    assert ys[0] == pytest.approx(-1 / 3) and ys[200] == 1
    assert all(y is None for y in ys[50:151])


def test_power_series_boundary():
    rows = calculate(r"f(x)=\sum_{n=1}^\infty \frac{x^n}{n}", "f(-1)", "f(1)", "f(2)")
    assert rows[1]["approx"].startswith("-0.693147")
    assert "error" in rows[2] and "error" in rows[3]


def test_index_assumptions_and_unresolved():
    rows = calculate(
        r"\sum_{n=0}^\infty \frac{x^n}{n!}",
        r"\sum_{n=1}^\infty \frac1{n^x}",
        r"\sum_{n=1}^\infty\frac{\sin(nx)}{n^2}",
        r"\sum_{n=0}^\infty\frac1n",
        r"\sum_{n=1}^\infty(-1)^n",
        r"\sum_{n=0}^4 n^2",
    )
    assert rows[0]["exact"] == "e^{x}"
    assert rows[1]["guards"] == "x > 1"
    assert "尚未求出" in rows[2]["note"]
    assert "error" in rows[3]
    assert "发散" in rows[4]["error"]
    assert rows[5]["exact"] == "30"


def test_shifted_geometric():
    e = evaluate_line(r"\sum_{j=0}^\infty \left(\frac{x-2}{3}\right)^j", "auto", Environment(), 12)
    x = e.var
    assert s.simplify(e.answer.expr - 3 / (5 - x)) == 0
    assert s.And(*e.answer.guards).as_set() == s.Interval.open(-1, 5)


@pytest.mark.parametrize(
    ("term", "lo", "domain", "radius"),
    [
        ("x^n/n", 1, s.Interval.Ropen(-1, 1), 1),
        ("x^n/n^2", 1, s.Interval(-1, 1), 1),
        ("((x-2)/3)^n/n", 1, s.Interval.Ropen(-1, 5), 3),
        ("((-x)/2)^n/n", 1, s.Interval.Lopen(-2, 2), 2),
        ("x^n/(n^2+1)", 1, s.Interval(-1, 1), 1),
        ("n!*x^n", 0, s.FiniteSet(0), 0),
        ("x^n/n!", 0, s.S.Reals, s.oo),
        ("1/n^x", 1, s.Interval.open(1, s.oo), None),
        ("(-1)^n/n^x", 1, s.Interval.open(0, s.oo), None),
        ("1/(n^2+x^2)", 1, s.S.Reals, None),
        ("(x-1)*x^n", 1, s.Interval.Lopen(-1, 1), None),
        ("x*2^n", 1, s.FiniteSet(0), None),
    ],
)
def test_domain(term, lo, domain, radius):
    answer = evaluate_line(f"sum({term},n,{lo},oo)", "query", Environment(), 12).answer
    assert s.And(*answer.guards).as_set().intersect(s.S.Reals) == domain
    assert answer.series.verdict.radius == radius


def test_endpoint_report():
    cards = Worksheet().handle(
        {"action": "details", "items": [{"latex": "sum(x^n/n,n,1,oo)", "mode": "query"}]}
    )["cards"]
    assert {c["latex"]: c["text"] for c in cards if c["title"] == "边界点"} == {
        "x = -1": "条件收敛",
        "x = 1": "发散",
    }
    assert any("不一致收敛" in c.get("text", "") for c in cards)


def test_extensions_and_fourier():
    rows = calculate(
        "f(x)=sum(x^n/(n*(n+1)),n,1,oo)",
        "f(0)",
        "f(1)",
        "f(2)",
        "g(x)=sum(sin(n*x)/n,n,1,oo)",
        "g(2*pi)",
        "g(pi/2)",
        "h(x)=sum(cos(n*x)/n,n,1,oo)",
        "h(2*pi)",
        "h(pi)",
    )
    assert rows[1]["exact"] == "0" and rows[2]["exact"] == "1" and "error" in rows[3]
    assert rows[5]["exact"] == "0" and rows[6]["exact"] == r"\frac{\pi}{4}"
    assert "error" in rows[8] and rows[9]["approx"].startswith("-0.693")


def test_complex_p_and_numeric_series():
    assert "re" in calculate("sum(1/n^x,n,1,oo)", domain="complex")[0]["guards"]
    assert "发散" in calculate("sum(1/n,n,1,oo)")[0]["error"]
    assert "判定收敛性" in calculate("sum(1/(n*log(n)^2),n,2,oo)")[0]["note"]
