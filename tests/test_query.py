"""Exercise both stages, including the storage boundary between query and worksheet."""

import pytest

from app.bridge import Api, query_state
from app.worksheet import Worksheet


def ask(latex, domain="real"):
    w = Worksheet()
    req = {"items": [{"latex": latex, "mode": "query"}], "domain": domain, "query": True}
    answer = w.handle({**req, "action": "calc"})["rows"][0]
    cards = w.handle({**req, "action": "details"})["cards"]
    return answer, {c["title"]: c.get("latex", c.get("text")) for c in cards}


@pytest.mark.parametrize(
    ("latex", "section", "match"),
    [
        ("x^3-3x+2", "零点", "-2, 1"),
        (r"\int_0^1 x^2 e^x\,dx", "原函数", "C"),
        (r"\lim_{x\to0}\frac{\sin x}{x}", "右极限", "1"),
        (r"\frac{d^2}{dx^2}\sin(x)", "一阶导数", r"\cos"),
        (r"\sum_{n=1}^\infty\frac1{n^2}", "前三项", r"\frac{1}{9}"),
        ("x^2+1=0", "在复数域中求解", "- i"),
        ("x^2-5x+6=0", "因式分解", "x - 3"),
        ("x^2-2=0", "解的近似值", "1.4142"),
        ("2026", "质因数分解", "1013"),
        ("5/2", "带分数", r"\frac{1}{2}"),
        ("3+4i", "模", "5"),
        (r"\begin{bmatrix}2&1\\1&2\end{bmatrix}", "行列式", "3"),
        (r"\frac{x^2-1}{x-1}", "实数连续区间", r"\cup"),
    ],
)
def test_followups(latex, section, match):
    answer, cards = ask(latex)
    assert not answer.get("error")
    assert match in cards[section]


def test_singular_matrix():
    _, cards = ask("[1,2;2,4]")
    assert cards["秩"] == "1" and "逆矩阵" not in cards


def test_independent_equation():
    assert ask("x=3")[0]["kind"] == "equation"
    assert ask("a:=3")[0]["kind"] == "variable"
    assert ask("f(x)=x^2")[0]["kind"] == "function"
    assert ask("x^2+1=0", "complex")[0]["exact"].endswith(r"\right\}")
    assert ask("x^2+1=0")[0]["note"] == "当前数域无解"


def test_no_history_in_saved_sheet(tmp_path):
    api = Api(tmp_path)
    history = [{"latex": "3+4", "domain": "complex", "digits": 12, "result": "discard"}]
    state = {"history": history, "domain": "real", "digits": 7, "view": "classic"}
    api.save_preferences(state, 2)
    api.save_preferences({**state, "history": []}, 1)
    assert not api.restore()
    assert "result" not in api.preferences()["history"][0]
    api.autosave(
        dict(name="A", version=1, domain="real", digits=12, items=[dict(latex="x", mode="auto")]), 1
    )
    assert "3+4" not in api._storage.read_text()
    assert api.preferences()["history"][0]["latex"] == "3+4"
    api.save_preferences({**state, "history": []}, 3)
    assert api.preferences()["history"] == []
    assert api.restore()["doc"]["items"][0]["latex"] == "x"


def test_isolation_through_real_worker(tmp_path):
    api = Api(tmp_path)
    a = {"items": [{"latex": "x=9"}, {"latex": "x+1"}], "action": "calc", "seq": 1}
    b = {"items": [{"latex": "x+1", "mode": "query"}], "query": True, "action": "calc", "seq": 2}
    try:
        assert api.calculate(a)["rows"][1]["exact"] == "10"
        assert api.calculate(b)["rows"][0]["exact"] == "x + 1"
        assert api.calculate({**a, "seq": 3})["rows"][1]["exact"] == "10"
    finally:
        api._runner.close()


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        {"history": "abc"},
        {"view": "other"},
        {"digits": 1},
        {"history": [{"latex": r"\href{a}", "digits": 12, "domain": "real"}]},
    ],
)
def test_invalid_preferences(bad):
    doc = {"history": [], "domain": "real", "digits": 12, "view": "classic"}
    if bad:
        doc.update(bad)
    with pytest.raises(ValueError):
        query_state(doc if bad else bad)


def test_query_guard():
    assert "error" in ask("expand((x+y+z)^1000)")[0]
    assert ask(r"\[\frac{1}{2}\]")[0]["exact"] == r"\frac{1}{2}"
    assert ask("1/0")[1] == {}
