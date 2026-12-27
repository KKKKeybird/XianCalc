"""Run against staged local assets with Playwright and the real SymPy worker."""

import mimetypes
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.bridge import Runner  # noqa: E402
from app.input import preview  # noqa: E402


def main():
    assets = Path(sys.argv[1]).resolve()
    out = assets.parent
    errors = []
    runner = Runner()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.getenv("CHROME_BIN") or None)
        page = browser.new_page(viewport={"width": 1160, "height": 760})
        page.set_default_timeout(9000)
        page.on(
            "console",
            lambda m: print(m.type, m.text[:220]) if m.type in ("error", "warning") else None,
        )
        page.on("pageerror", lambda e: errors.append(str(e)) or print("ERROR", e))
        page.expose_function("compute", runner.request)
        page.expose_function("interpret", preview)
        page.add_init_script("""window.pywebview={api:{
            preview:async s=>window.interpret(s),restore:async()=>({doc:JSON.parse(localStorage.getItem('doc')||'null')}),
            preferences:async()=>JSON.parse(localStorage.getItem('prefs')||'{}'),
            save_preferences:async d=>{localStorage.setItem('prefs',JSON.stringify(d))},
            calculate:async r=>{(window.actions??=[]).push(r.action);return window.compute(r)},
            autosave:async d=>{window.lastDoc=d;localStorage.setItem('doc',JSON.stringify(d))},
            cancel:async()=>{},copy:async s=>{window.copied=s}
        }};""")

        def route(r):
            if not r.request.url.startswith("http://localhost/"):
                errors.append(r.request.url)
                return r.abort()
            f = assets / r.request.url.split("localhost/")[1].split("?")[0]
            if not f.is_file():
                print("missing", f.name)
                return r.fulfill(status=404)
            r.fulfill(
                path=f, content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream"
            )

        page.route("**/*", route)
        page.goto("http://localhost/index.html")
        page.wait_for_function("!!classic && classic.visible && document.fonts.status==='loaded'")
        assert not page.locator("aside").is_visible()
        assert not page.locator("main").is_visible()
        page.wait_for_timeout(240)
        page.screenshot(path=out / "classic.png")
        page.locator(".sample").first.click()
        page.wait_for_function(
            "!classic.busy && document.querySelectorAll('.result-pod').length>=5"
        )
        page.wait_for_timeout(190)
        page.screenshot(path=out / "report.png")
        assert page.locator(".primary-answer").is_visible()
        assert page.locator(".answer-pod h2").inner_text() == "因式分解"
        page.locator(".answer-pod .query-copy").first.click()
        assert page.evaluate("window.copied.includes('x')")
        page.locator("#clearQuery").click()
        page.wait_for_function("document.activeElement===classic.mf")
        page.keyboard.type("1/3", delay=50)
        assert page.evaluate("classic.latex") == r"\frac13"
        page.keyboard.press("Enter")
        page.wait_for_function("!classic.busy && !!document.querySelector('.decimal-answer')")
        assert "33333" in page.locator(".decimal-answer").inner_text()
        page.locator("#querySource").click()
        page.locator("textarea").fill(r"\int_{0}^{1}x^2 e^x\,dx")
        page.locator("dialog .primary").click()
        page.wait_for_function(
            "!classic.busy && document.querySelector('.result-pod h3')?.textContent==='原函数'"
        )
        page.wait_for_function("document.querySelector(\x27#toast\x27).hidden")
        page.wait_for_timeout(200)
        page.screenshot(path=out / "integral.png")
        page.locator("#clearQuery").click()
        page.locator(".sample").nth(5).click()
        page.wait_for_function(
            "!classic.busy && document.querySelectorAll('.result-pod').length>=9"
        )
        assert "特征值（含重数）" in page.locator("#queryResults").inner_text()
        page.screenshot(path=out / "matrix.png")
        page.locator("#querySource").click()
        page.locator("textarea").fill("Sum[Power[x,-n],{n,1,+∞}]")
        page.locator("dialog .primary").click()
        page.wait_for_function(
            "!classic.busy && classic.row?.convergence && !!document.querySelector('.query-conditions')"
        )
        assert page.evaluate(r"classic.row.exact==='\\frac{1}{x - 1}'")
        assert "部分和" in page.locator("#queryResults").inner_text()
        assert "收敛条件" in page.locator(".query-conditions").inner_text()
        assert not page.locator("aside").is_visible()
        page.wait_for_timeout(250)
        page.screenshot(path=out / "function-series.png")
        page.locator(".answer-pod .query-copy").click()
        assert "> 1" in page.evaluate("window.copied")
        page.locator("#history").click()
        assert page.locator(".history-line").count() == 5
        page.locator(".history-line .history-item").last.click()
        page.wait_for_function("!classic.busy && classic.latex.includes('x^3')")
        assert page.evaluate("!window.actions.includes('plot') && !window.lastDoc")
        page.set_viewport_size({"width": 420, "height": 610})
        page.wait_for_timeout(120)
        page.screenshot(path=out / "compact.png")
        assert page.evaluate(
            "document.body.scrollWidth<=420 && document.querySelector('#classic').scrollWidth<=420"
        )
        page.set_viewport_size({"width": 1160, "height": 760})
        page.locator("#workMode").click()
        page.wait_for_function("cards.length>1 && plot.curves.length===2 && saved")
        page.screenshot(path=out / "preview.png")
        page.locator("#classicMode").click()
        assert page.locator(".primary-answer").is_visible()
        page.locator("#workMode").click()
        page.reload()
        page.wait_for_function(
            "!!classic && !classic.visible && !dirty && cards.length>1 && plot.curves.length===2"
        )
        print("PASS: classic keyboard, LaTeX, reports, history, mode persistence, no hidden plots")
        page.locator(".row").nth(1).locator(".more").click()
        page.locator("#popover").get_by_text("求导", exact=True).click()
        page.wait_for_function("!dirty && results[2]?.kind==='diff'")
        assert page.evaluate("results[2].exact === results[3].exact")
        page.locator(".row").nth(1).locator(".more").click()
        page.locator("#popover").get_by_text("求零点", exact=True).click()
        page.wait_for_function("!dirty && results[2]?.kind==='solve'")
        page.get_by_title("工作区菜单").click()
        page.get_by_text("示例 · 可去间断点").click()
        page.get_by_text("继续").click()
        page.wait_for_function("!dirty && results[3].error && plot.curves[0]?.holes.length")
        page.wait_for_function("saved && cards.length>1")
        page.screenshot(path=out / "hole.png")
        assert page.evaluate("plot.curves[0].holes[0]") == [2, 4]
        page.locator(".slider input").evaluate("x=>{x.value=3;x.dispatchEvent(new Event('input'))}")
        page.wait_for_function(
            "!dirty && results[3].exact==='5' && plot.curves[0]?.holes[0][0]===3"
        )
        page.locator("#source").click()
        page.locator("textarea").fill(r"f(x)=\sin(x)")
        page.get_by_text("应用", exact=True).click()
        page.wait_for_function("!dirty && results[1].graph.includes('sin')")
        page.locator("#newRow").click()
        page.wait_for_timeout(180)
        page.keyboard.type("sqrt", delay=65)
        page.keyboard.type("8")
        page.wait_for_timeout(550)
        print("typing:", page.evaluate("[current(), output(),fields[doc.active].mf.value]"))
        assert page.evaluate(r"output().exact==='2 \\sqrt{2}'")
        page.screenshot(path=out / "input.png")

        def type_formula(text):
            page.wait_for_function("!dirty")
            page.locator(".row.selected math-field").click()
            page.evaluate("fields[doc.active].mf.setValue('')")
            page.wait_for_timeout(150)
            if not page.evaluate("document.activeElement === fields[doc.active].mf"):
                page.locator(".row.selected math-field").click()
            page.keyboard.type(text, delay=44)
            page.wait_for_function("!dirty && current().latex.length>0")
            print(text, page.evaluate("[doc.domain, current().latex,output()]"))
            return page.evaluate("output()")

        assert type_formula("1/3")["exact"] == r"\frac{1}{3}"
        page.locator("#prefs").click()
        page.locator("dialog select").select_option("complex")
        page.locator("dialog input").fill("32")
        page.get_by_text("应用", exact=True).click()
        page.wait_for_function("!dirty && output().approx.length>30")
        assert type_formula("sqrt(-1)")["exact"] == "i"
        assert type_formula("diff(x^3,x)")["exact"] == r"3 x^{2}"
        assert type_formula("2pi")["exact"] == r"2 \pi"
        assert type_formula("log(1)")["exact"] == "0"
        assert type_formula("a:=2")["kind"] == "variable"
        page.locator(".row").last.locator(".more").click()
        page.get_by_text("冻结结果副本", exact=True).click()
        assert page.locator(".snapshot").count() == 1
        page.locator(".row").last.locator(".more").click()
        page.get_by_text("作为方程", exact=True).click()
        page.wait_for_function("!dirty")
        assert page.evaluate("current().snapshot==='2' && output().kind==='equation'")
        page.locator(".row").last.locator(".more").click()
        page.get_by_text("自动识别", exact=True).click()
        assert type_formula("1/3")["exact"] == r"\frac{1}{3}"
        page.locator(".snapshot").click()
        page.locator("#help").click()
        page.locator(".examples button").nth(2).click()
        page.wait_for_function("!dirty && output().kind==='limit'")
        assert page.evaluate("output().exact==='1'")
        page.locator("[data-tab=analysis]").click()
        assert page.locator("#analysis").is_visible()
        page.locator("[data-tab=vars]").click()
        assert page.locator("#vars .var").count() >= 2
        page.locator("[data-tab=graph]").click()
        page.locator("#zoomIn").click()
        assert page.evaluate("plot.view.span<14")
        page.locator("#home").click()
        page.set_viewport_size({"width": 520, "height": 620})
        page.wait_for_timeout(120)
        page.screenshot(path=out / "small.png")
        page.locator("#toggle").click()
        assert page.locator("#viewport").is_visible()
        page.locator("#hide").click()
        assert not page.locator("#viewport").is_visible()
        print(
            "PASS: typing, menus, holes, slider, freeze, precision, help, panes, zoom, narrow layout"
        )

        page.set_viewport_size({"width": 1160, "height": 840})
        page.locator("#classicMode").click()

        def reset():
            page.evaluate("classic.fill('')")
            page.wait_for_function("document.activeElement===classic.mf")
            page.wait_for_timeout(80)

        def enter():
            page.keyboard.press("Enter")
            page.wait_for_function(
                "!classic.busy && !document.querySelector('#queryResults').hidden"
            )

        for keys, expected in [
            ("1/2+1/3", r"\frac12+\frac13"),
            ("x^12+1", "x^{12}+1"),
            ("1/2/3", r"\frac{\frac12}{3}"),
            ("x^-n+1", "x^{-n}+1"),
            ("x^2<=4", r"x^2\le4"),
            ("1/(2+3)", r"\frac{1}{\left(2+3\right)}"),
        ]:
            reset()
            page.keyboard.type(keys, delay=28)
            assert page.evaluate("classic.latex") == expected, (
                keys,
                page.evaluate("classic.latex"),
            )
            if keys == "1/2+1/3":
                enter()
                assert page.evaluate("classic.row.exact") == r"\frac{5}{6}"
        reset()
        page.keyboard.type("x^")
        page.keyboard.press("Backspace")
        assert page.evaluate("classic.latex") == "x"
        page.keyboard.type("+3", delay=35)
        page.keyboard.press("Control+z")
        assert page.evaluate("classic.latex") != "x+3"
        page.keyboard.press("Control+Shift+z")
        assert page.evaluate("classic.latex") == "x+3"
        for toolbar in [False, True]:
            reset()
            if toolbar:
                page.get_by_title("求和", exact=True).click()
                page.get_by_title("无穷", exact=True).click()
            else:
                page.keyboard.type("sumoo", delay=52)
            page.keyboard.press("Tab")
            page.keyboard.type("x^-n", delay=43)
            assert page.evaluate("classic.latex") == r"\sum_{n=1}^{\infty}x^{-n}"
            enter()
            assert "部分和" in page.locator("#queryResults").inner_text()
        reset()
        page.evaluate("""() => {
          const dt=new DataTransfer();dt.setData('text/plain','sum x^n/n from n=1 to infinity');
          classic.mf.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));
        }""")
        page.wait_for_selector("#interpretation .math")
        assert page.locator("#plain").is_visible()
        enter()
        assert "条件收敛" in page.locator("#queryResults").inner_text()
        assert "一致收敛" in page.locator("#queryResults").inner_text()
        page.wait_for_timeout(180)
        page.screenshot(path=out / "series.png")
        page.locator("#typeset").click()
        page.wait_for_function("document.activeElement===classic.mf")
        enter()
        assert "条件收敛" in page.locator("#queryResults").inner_text()
        page.locator("#linear").click()
        page.locator("#plain").fill("sum(")
        page.wait_for_selector("#interpretation .error")
        page.locator("#typeset").click()
        page.wait_for_function("!classic.plain.enabled")
        page.locator("#linear").click()
        assert page.locator("#plain").input_value() == "sum("
        page.locator("#plain").fill("求导 x^3")
        enter()
        assert page.evaluate("classic.row.exact") == "3 x^{2}"
        page.locator("#plain").fill("x^2 <= 4")
        enter()
        assert page.evaluate("classic.row.kind") == "inequality"
        for source, kind, fragment in [
            ("solve x+y=3,x-y=1", "system", "行最简形"),
            ("y''+y=0,y(0)=1,y'(0)=0", "ode", "代回原方程"),
            ("eigenvalues([2,1;1,2])", "eigenvalues", "代数重数"),
            ("nsolve(cos(x)-x,x,1)", "nsolve", "残差"),
            ("maximize x*(1-x) from 0 to 1", "maximize", "对应的自变量"),
        ]:
            page.locator("#plain").fill(source)
            enter()
            assert page.evaluate("classic.row.kind") == kind
            assert fragment in page.locator("#queryResults").inner_text()
            assert page.locator(".primary-answer .ML__error").count() == 0
            if kind == "system":
                page.wait_for_function("document.querySelector('#toast').hidden")
                page.screenshot(path=out / "system.png")
                page.locator("#typeset").click()
                page.wait_for_function("document.activeElement===classic.mf")
                enter()
                assert page.evaluate("classic.row.kind") == "system"
                page.locator("#linear").click()
        page.set_viewport_size({"width": 420, "height": 610})
        assert page.evaluate("document.querySelector('#classic').scrollWidth<=420")
        print(
            "PASS: editing, slots, paste, text preview, round trip, series analysis and inequalities"
        )

        # Keep real MathLive fields and worker results alive across language changes.
        switch = page.locator("#language")
        assert page.locator("html").get_attribute("lang") == "zh-CN"
        state = page.evaluate("[classic.settings.history, classic.row, window.actions]")
        switch.click()
        assert page.evaluate(
            "document.documentElement.lang === 'en' && MathfieldElement.locale === 'en'"
        )
        assert page.title() == "XianCalc"
        assert page.locator("#plain").get_attribute("aria-label") == "Text query"
        assert page.locator("#plain").input_value() == "maximize x*(1-x) from 0 to 1"
        assert page.locator("#interpretation small").inner_text() == "Parsed as"
        assert "Maximum and maximizers" in page.locator("#queryResults").inner_text()
        assert "Where the extremum occurs" in page.locator("#queryResults").inner_text()
        assert page.evaluate("[classic.settings.history, classic.row, window.actions]") == state
        assert page.evaluate("document.body.scrollWidth<=420 && $('#classic').scrollWidth<=420")
        assert page.evaluate("!!$('#workMode svg') && !!$('#seeAll svg')")
        page.set_viewport_size({"width": 1160, "height": 760})
        for query in ("求导 x^3", "differentiate x^3"):
            page.locator("#plain").fill(query)
            enter()
            assert page.evaluate("classic.row.exact") == "3 x^{2}"
            assert page.locator(".answer-pod h2").inner_text() == "Derivative"
        page.locator("#plain").fill("critical(x^2,x)")
        enter()
        assert "Stationary points" in page.locator(".answer-pod h2").inner_text()
        page.locator("#plain").fill("sum(")
        page.wait_for_selector("#interpretation .error")
        assert page.locator("#interpretation").inner_text() == "Complete the parentheses."
        page.locator("#typeset").click()
        page.wait_for_function("!classic.plain.enabled")
        switch.click()
        page.locator("#linear").click()
        assert page.locator("#plain").input_value() == "sum("
        page.wait_for_selector("#interpretation .error")
        assert page.locator("#interpretation").inner_text() == "请补全括号"

        reset()
        page.keyboard.type("1/2", delay=40)
        page.wait_for_function("fieldContext(classic.mf).part === 'denominator'")
        before = page.evaluate("[classic.mf.value, classic.mf.selection]")
        switch.click()
        assert page.evaluate("document.activeElement === classic.mf")
        assert page.evaluate("[classic.mf.value, classic.mf.selection]") == before
        assert "Denominator" in page.locator("#queryHint").inner_text()
        page.keyboard.type("/3", delay=40)
        assert page.evaluate("classic.latex") == r"\frac{\frac12}{3}"
        for keys, expected in [("x^12+1", "x^{12}+1"), ("sqrt8+2", r"\sqrt8+2")]:
            reset()
            page.keyboard.type(keys, delay=55)
            assert page.evaluate("classic.latex") == expected
        reset()
        page.keyboard.type("x^")
        page.keyboard.press("Backspace")
        assert page.evaluate("classic.latex") == "x"
        reset()
        page.get_by_title("Sum", exact=True).click()
        page.get_by_title("Infinity", exact=True).click()
        page.keyboard.press("Tab")
        page.keyboard.type("x^-n", delay=43)
        enter()
        assert page.evaluate("window.xianTestState().geometric")
        assert "Partial sum" in page.locator("#queryResults").inner_text()
        reset()
        page.locator(".sample").first.click()
        page.wait_for_function("!classic.busy && !!$('[data-card=zeros]')")
        assert page.locator(".answer-pod h2").inner_text() == "Factorization"
        order = page.evaluate("$$('.result-pod').map(c => c.dataset.card)")
        assert order[:2] == ["zeros", "stationary"]
        switch.click()
        assert page.locator(".answer-pod h2").inner_text() == "因式分解"
        assert page.evaluate("$$('.result-pod').map(c => c.dataset.card)") == order

        page.locator("#workMode").click()
        page.wait_for_function("!dirty && saved && fields.length > 0")
        page.locator(".row").nth(1).locator("math-field").click()
        page.wait_for_function("cards.length > 1 && !analyzing")
        original = page.evaluate("[doc, results, plot.view, fields[1].mf.selection]")
        switch.click()
        assert page.locator("#title").inner_text() == "Removable discontinuity"
        assert (
            "Zeros" in page.locator("#quick").inner_text()
            or "First derivative" in page.locator("#quick").inner_text()
        )
        assert page.evaluate("[doc, results, plot.view, fields[1].mf.selection]") == original
        page.reload()
        page.wait_for_function(
            "!!classic && !classic.visible && !dirty && results.length === doc.items.length"
        )
        assert page.evaluate("classic.settings.language") == "en"
        assert page.locator("#workMode").inner_text() == "Workspace"
        assert page.locator("#title").inner_text() == "Removable discontinuity"
        assert page.evaluate("plot.view.y") == 1.5
        assert page.evaluate("results[1].exact") == original[1][1]["exact"]
        page.locator("#file").click()
        page.get_by_text("Rename", exact=True).click()
        page.locator("dialog input").fill("可去间断点")
        page.locator("dialog .primary").click()
        page.wait_for_function("saved && !doc.template")
        switch.click()
        switch.click()
        assert page.locator("#title").inner_text() == "可去间断点"
        assert not page.evaluate("'language' in doc")
        print("PASS: language switch, live results, bilingual input, editor and persistence")
        browser.close()
    runner.close()
    assert not errors, errors


if __name__ == "__main__":
    main()
