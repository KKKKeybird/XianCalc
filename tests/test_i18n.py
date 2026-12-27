"""Language is a presentation preference, independent of the math language."""

from string import Formatter

import pytest

from app.bridge import Api, query_state, workspace_types
from app.input import preview
from app.messages import MESSAGES
from app.worksheet import Worksheet


def test_language_preference_migration_and_round_trip(tmp_path):
    api = Api(tmp_path)
    old = {
        "view": "workbench",
        "domain": "complex",
        "digits": 32,
        "history": [{"latex": "x^2+1", "digits": 7, "domain": "real"}],
    }
    assert query_state(old) == {**old, "language": "zh-CN"}
    for bad in ("fr", "", None, ["en"]):
        assert query_state({**old, "language": bad}) == query_state(old)
    api.save_preferences({**old, "language": "en"}, 2)
    api.save_preferences(old, 1)
    assert Api(tmp_path).preferences() == {**old, "language": "en"}
    assert api.restore() == {}
    assert workspace_types("en") == ("XianCalc workspace (*.xian)",)


def test_message_parameters_match():
    def fields(template):
        return sorted(k for _, k, _, _ in Formatter().parse(template) if k is not None)

    for key, (zh, en) in MESSAGES.items():
        assert zh and en and fields(zh) == fields(en), key


@pytest.mark.parametrize(
    "chinese,english",
    [
        ("求导 x^3", "differentiate x^3"),
        ("积分 x^2 从0到1", "integrate x^2 from 0 to 1"),
        ("求和 x^n/n，n=1到无穷", "sum x^n/n from n=1 to infinity"),
    ],
)
def test_both_input_languages_compile_to_the_same_math(chinese, english):
    assert preview(chinese)["latex"] == preview(english)["latex"]


def test_stable_metadata_and_cached_results():
    w = Worksheet()
    req = {"items": [{"mode": "query", "latex": "x^3-3x+2"}], "action": "details"}
    cards = w.handle(req)["cards"]
    factor = next(c for c in cards if c["titleId"] == "factor")
    assert (factor["title"], factor["titleEn"]) == ("因式分解", "Factorization")
    assert w.handle(req)["cards"] == cards
    assert preview("x+@") == {
        "error": "暂不支持符号 @",
        "errorId": "unsupportedSymbol",
        "errorEn": "Unsupported symbol @.",
    }
    text = preview("solve x+y=3,2x+2y=6")["latex"]
    request = {"items": [{"latex": text}], "action": "calc"}
    row = w.handle(request)["rows"][0]
    assert row["noteId"] == "freeReal" and "y" in row["noteEn"]
    cards = w.handle({**request, "action": "analyze", "index": 0})["cards"]
    assert cards[-1]["titleId"] == "augmentedRref"
