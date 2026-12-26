import pytest

from app.worksheet import Worksheet


def request(*lines, domain="real", digits=12, **kwargs):
    return {
        "action": "calc",
        "domain": domain,
        "digits": digits,
        "items": [{"latex": line} if isinstance(line, str) else line for line in lines],
        **kwargs,
    }


def calc(*lines, **opts):
    return Worksheet().handle(request(*lines, **opts))["rows"]


@pytest.mark.parametrize(
    "text,exact",
    [
        ("2+3*4", "14"),
        ("-2^2", "-4"),
        ("2^3^2", "512"),
        (r"\frac13", r"\frac{1}{3}"),
        (r"\frac{1}{2}+\frac12", "1"),
        (r"\sqrt8", r"2 \sqrt{2}"),
        (r"\sqrt[3]{-8}", "-2"),
        ("0.1+0.2", r"\frac{3}{10}"),
        ("50%", r"\frac{1}{2}"),
        (r"2\sin\left(\frac{\pi}{6}\right)", "1"),
        (r"\ln(e)", "1"),
        (r"\log_2(8)", "3"),
        ("5!", "120"),
        (r"\frac{d^2}{dx^2}x^4", r"12 x^{2}"),
        (r"\operatorname{\mathrm{diff}}\left(x^3,x\right)", r"3 x^{2}"),
        (r"\int_0^1 x^2\,dx", r"\frac{1}{3}"),
        (r"\int_{0}^{\infty} e^{-x}\,\mathrm{d}x", "1"),
        (r"\lim_{x\to 0}\frac{\sin(x)}{x}", "1"),
        (r"\sum_{n=1}^{\infty}\frac{1}{n^2}", r"\frac{\pi^{2}}{6}"),
        (r"\prod_{k=1}^{4}k", "24"),
        ("det([1,2;3,4])", "-2"),
        (r"\det(\begin{pmatrix}1&2\\3&4\end{pmatrix})", "-2"),
        ("trace([1,2;3,4])", "5"),
        ("rank([1,2;2,4])", "1"),
        ("solve(x^2-4,x)", r"\left\{-2, 2\right\}"),
        ("factor(x^2-1)", r"\left(x - 1\right) \left(x + 1\right)"),
        ("expand((x+1)^2)", r"x^{2} + 2 x + 1"),
        ("(x+1)^3", r"\left(x + 1\right)^{3}"),
        (r"\sqrt{x^2}", r"\left|{x}\right|"),
    ],
)
def test_exact(text, exact):
    row = calc(text)[0]
    assert row.get("exact") == exact, row


@pytest.mark.parametrize(
    "text",
    [
        r"\lim_{x\to 0}\frac1x",
        "1/0",
        "0^0",
        "sqrt(-1)",
        "a=a+1",
        "f(f)=f",
        r"\int_{-1}^1\frac1x dx",
        "1+",
        r"\placeholder{}",
        r"\sin^{-1}(x)",
        r"\unknown{x}",
        r"\operatorname{unknown}(3)",
        "1..2",
        "2^999999",
        "5000!",
        r"__import__('os')",
        "x=2=3",
        "[1,2;3]",
        "x" * 1025,
    ],
)
def test_rejected(text):
    assert "error" in calc(text)[0]


def test_function_hole_and_incremental_recalculation():
    sheet = Worksheet()
    data = request(
        "a=2",
        r"f(x)=\frac{x^2-a^2}{x-a}",
        r"f^{\prime}\left(x\right)",
        "f(2)",
        r"\int_0^1 f(x)\,dx",
    )
    rows = sheet.handle(data)["rows"]
    assert rows[1]["guards"] == rows[2]["guards"] == r"x \neq 2"
    assert rows[2]["exact"] == "1" and "未定义" in rows[3]["error"]
    assert rows[4]["exact"] == r"\frac{5}{2}"
    plot = {"action": "plot", "indices": [1], "left": -6, "right": 6, "count": 480}
    assert sheet.handle({**data, **plot})["curves"][0]["holes"] == [[2, 4]]
    data["items"][0]["latex"] = "a=3"
    more = sheet.handle(data)["rows"]
    assert more[1]["guards"] == r"x \neq 3"
    assert more[3]["exact"] == "5" and more[4]["exact"] == r"\frac{7}{2}"
    assert sheet.handle({**data, **plot})["curves"][0]["holes"] == [[3, 6]]
    first = sheet.entries[0]
    data["items"][3]["latex"] = "f(3)"
    assert "error" in sheet.handle(data)["rows"][3]
    assert sheet.entries[0] is first


def test_scoping_and_assignments():
    rows = calc(
        r"a\coloneq2",
        "b=a+3",
        "b^2",
        "a=8",
        "b^2",
        "x=5",
        "f(x)=x^2",
        "f(3)",
        "diff(x^2,x)",
        {"latex": "x=7", "mode": "equation"},
        "x",
    )
    assert [rows[i]["exact"] for i in (2, 4, 7, 8, 10)] == ["25", "25", "9", "2 x", "5"]
    assert rows[9]["kind"] == "equation"
    assert rows[9]["exact"] == r"x\in \left\{7\right\}"


def test_domain_restrictions():
    rows = calc("x/x=1", "1/(1/x)", r"\sqrt{x}^2", "x^2+1=0", "x^2=x", "x/x=x+1")
    assert r"\infty" in rows[0]["exact"] and "0" in rows[0]["exact"]
    assert rows[1]["guards"] == r"x \neq 0"
    assert "ge" in rows[2]["guards"]
    assert rows[3]["note"] == "当前数域无解"
    assert "0, 1" in rows[4]["exact"]
    assert rows[5]["note"] == "当前数域无解"
    complex_rows = calc("x^2+1=0", r"\sqrt{-1}", domain="complex")
    assert "i" in complex_rows[0]["exact"] and complex_rows[1]["exact"] == "i"


def test_graph_and_analysis():
    sheet = Worksheet()
    data = request("f(x)=x^3-3x", "1/x", r"\sqrt{x}")
    cards = sheet.handle({**data, "action": "analyze", "index": 0})["cards"]
    results = {c["title"]: c["latex"] for c in cards}
    assert results["一阶导数"] == "3 x^{2} - 3"
    assert results["驻点横坐标"] == r"\left\{-1, 1\right\}"
    curves = sheet.handle(
        {**data, "action": "plot", "indices": [0, 1, 2], "left": -4, "right": 4, "count": 240}
    )["curves"]
    assert curves[0]["values"][120] == 0
    assert curves[1]["holes"] == [] and curves[1]["values"][120] is None
    assert curves[2]["values"][60] is None and curves[2]["values"][150] == 1


def test_precision():
    row = calc("1/7", digits=60)[0]
    assert row["approx"].startswith("0." + "142857" * 9)
    assert row["exact"] == r"\frac{1}{7}"
