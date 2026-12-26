from concurrent.futures import ThreadPoolExecutor
from time import sleep

import pytest

from app.bridge import Api, Runner, read, validate, write


def test_save_and_restore(tmp_path):
    api = Api(tmp_path)
    doc = dict(
        version=1,
        name="第一份",
        digits=12,
        domain="real",
        active=0,
        items=[dict(latex="1/3", mode="auto", snapshot=r"\frac13")],
    )
    assert not api.restore()
    api.autosave(doc, 2)
    api.autosave({**doc, "name": "older"}, 1)
    assert api.restore()["doc"] == doc
    target = tmp_path / "数学.xian"
    write(target, doc)
    assert read(target) == doc
    with pytest.raises(ValueError):
        write(target, {**doc, "version": -1})
    assert read(target) == doc
    for changes in [
        dict(items=[]),
        dict(items=[{"latex": r"\href{foo}", "mode": "auto"}]),
        dict(domain="bad"),
        dict(digits=0),
    ]:
        with pytest.raises(ValueError):
            validate({**doc, **changes})


def test_worker_timeout_and_recovery():
    runner = Runner()
    req = {"seq": 1, "action": "calc", "items": [{"latex": "2+2"}]}
    try:
        assert "超时" in runner.request(req, timeout=0.001)["error"]
        assert runner.request({**req, "seq": 2})["rows"][0]["exact"] == "4"
        trig = runner.request({**req, "seq": 3, "items": [{"latex": r"\sin(x)=0"}]}, timeout=4)
        assert r"\mathbb{Z}" in trig["rows"][0]["exact"]
    finally:
        runner.close()


def test_cancel_running_request():
    runner = Runner()
    req = {"seq": 1, "items": [{"latex": "3+4"}], "action": "calc"}
    try:
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(runner.request, req)
            sleep(0.04)
            runner.cancel(1)
            assert future.result(timeout=3) == {"cancelled": True}
        assert runner.request({**req, "seq": 2})["rows"][0]["exact"] == "7"
    finally:
        runner.close()
