"""XianCalc desktop entry point."""

import multiprocessing
import sys
from pathlib import Path


def run():
    import webview

    from app.bridge import Api

    testing = "--self-test" in sys.argv
    if testing:
        import tempfile

        tmp = tempfile.TemporaryDirectory(prefix="xiancalc-check-")
    api = Api(Path(tmp.name) if testing else None)
    asset_dir = Path(__file__).resolve().parent / "public"
    if not asset_dir.is_dir():
        raise SystemExit("Run python scripts/build.py run to stage the offline resources.")
    webview.settings["ALLOW_FILE_URLS"] = False
    window = webview.create_window(
        "弦算  ·  XianCalc",
        str(asset_dir / "index.html"),
        js_api=api,
        width=1160,
        height=800,
        min_size=(420, 510),
        text_select=True,
        background_color="#ffffff",
    )
    api._window = window
    window.events.closed += api._runner.close
    checks = []

    def self_test():
        import json
        import time

        try:
            t = time.monotonic()
            for _ in range(200):
                if window.evaluate_js("!!(window.xianTestState?.().classicReady)"):
                    break
                time.sleep(0.1)
            else:
                raise AssertionError("classic query did not initialize")
            window.evaluate_js("document.getElementById('language').click()")
            assert window.evaluate_js("document.documentElement.lang === 'en'")
            window.evaluate_js("document.querySelector('.sample').click()")
            for _ in range(200):
                if window.evaluate_js("window.xianTestState().report"):
                    break
                time.sleep(0.1)
            else:
                raise AssertionError("single-column analysis did not complete")
            assert window.evaluate_js("document.querySelector('main').hidden")
            assert (
                window.evaluate_js("document.querySelector('.answer-pod h2').textContent")
                == "Factorization"
            )
            assert api.preferences()["language"] == "en"
            assert window.evaluate_js("window.xianTestState().curves") == 0
            window.evaluate_js("document.getElementById('workMode').click()")
            for _ in range(120):
                state = window.evaluate_js("""(() => {
                    const s=window.xianTestState?.();
                    return s || {loading:true,fields:document.querySelectorAll('math-field').length,
                                 error:window.xianError || '',title:document.title};
                })()""")
                if state and state.get("ready"):
                    break
                time.sleep(0.15)
            print(
                json.dumps(
                    {"seconds": round(time.monotonic() - t, 2), "state": state}, ensure_ascii=False
                ),
                flush=True,
            )
            assert state["ready"] and state["curves"] == 2 and state["result"] == "- \\frac{5}{4}"
            assert state["fonts"] and state["saved"]
            window.evaluate_js("document.querySelector('#newRow').click()")
            time.sleep(0.35)
            window.evaluate_js("""(() => {const f=Array.from(document.querySelectorAll("#rows math-field")).pop();
                f.insert('1+2'); f.dispatchEvent(new Event("input"));})()""")
            for _ in range(40):
                time.sleep(0.12)
                if window.evaluate_js("window.xianTestState().result") == "3":
                    break
            else:
                raise AssertionError("new row calculation")
            time.sleep(0.35)
            assert api.restore()["doc"]["items"][-1]["latex"] == "1+2"
            window.evaluate_js("document.getElementById('classicMode').click()")
            assert window.evaluate_js("window.xianTestState().report")
            assert api.preferences()["history"][0]["latex"] == "x^3-3x+2"
            window.evaluate_js("document.querySelector('#clearQuery').click()")
            window.evaluate_js("document.querySelector('#moreExamples').click()")
            window.evaluate_js("document.querySelector('.sample:last-child').click()")
            for _ in range(120):
                if window.evaluate_js(
                    "!!document.querySelector('.query-conditions') && !!document.querySelector('.result-pod')"
                ):
                    break
                time.sleep(0.1)
            else:
                raise AssertionError("conditional geometric series report did not complete")
            # GTK passes the script character count to an API expecting UTF-8 bytes.
            # Check language-independent card IDs in the page and keep injected code ASCII.
            assert window.evaluate_js("window.xianTestState().geometric")
            window.evaluate_js("""(() => {
                document.getElementById('linear').click();
                const field=document.getElementById('plain');
                field.value='sum x^n/n from n=1 to infinity';
                field.dispatchEvent(new Event('input'));
                document.getElementById('submitQuery').click();
            })()""")
            for _ in range(110):
                if window.evaluate_js("window.xianTestState().powerSeries"):
                    break
                time.sleep(0.1)
            else:
                raise AssertionError("text preview or convergence report did not complete")
            for source, kind, fragment in [
                ("Solve[{x+y==3,x-y==1},{x,y}]", "system", "2,"),
                ("y''+y=0,y(0)=1,y'(0)=0", "ode", r"\cos"),
                ("Eigenvalues[{{2,1},{1,2}}]", "eigenvalues", "3"),
                ("nsolve(cos(x)=x,x,1)", "nsolve", "0.739085"),
                ("nint(sin(cos(x)),x,0,1)", "nint", "0.738642"),
            ]:
                window.evaluate_js(
                    """(() => {
                    const field=document.getElementById('plain');
                    field.value=%s;
                    field.dispatchEvent(new Event('input'));
                    document.getElementById('submitQuery').click();
                })()"""
                    % json.dumps(source)
                )
                for _ in range(110):
                    state = window.evaluate_js("window.xianTestState().mathResult")
                    if state and state.get("kind") == kind and fragment in state["exact"]:
                        break
                    time.sleep(0.1)
                else:
                    raise AssertionError(f"native query failed: {kind}")
            print(
                "PASS: systems, ODE, eigenvalues, numerical root and integral, text preview, endpoints, conditional series, query report, switch, native WebView, local fonts, worker, plot, edit, session",
                flush=True,
            )
            checks.append(True)
        except Exception as exc:
            print("FAIL:", repr(exc), flush=True)
        finally:
            window.destroy()

    labels = {
        "global.saveFile": "保存工作区",
        "global.cancel": "取消",
        "global.quit": "退出",
        "global.ok": "确定",
        "linux.openFile": "打开工作区",
        **{
            "cocoa.menu." + key: name
            for key, name in {
                "about": "关于",
                "services": "服务",
                "view": "显示",
                "edit": "编辑",
                "hide": "隐藏",
                "hideOthers": "隐藏其他",
                "showAll": "全部显示",
                "quit": "退出",
                "fullscreen": "进入全屏幕",
                "cut": "剪切",
                "copy": "拷贝",
                "paste": "粘贴",
                "selectAll": "全选",
            }.items()
        },
    }
    # Native menus are built once at startup. Use pywebview's English defaults.
    if api.preferences().get("language") == "en":
        labels = {}
    webview.start(self_test if testing else None, private_mode=True, localization=labels)
    api._runner.close()
    if testing:
        tmp.cleanup()
        if not checks:
            raise SystemExit(1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    run()
