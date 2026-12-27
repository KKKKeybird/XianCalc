# PyInstaller executes this in the staging directory.
import sys

mac = sys.platform == "darwin"
excluded = [
    "pytest", "playwright", "tkinter", "IPython", "matplotlib", "numpy", "scipy",
    "pandas", "PySide6", "PyQt6", "PIL",
]
a = Analysis(["main.py"], pathex=[], binaries=[], hiddenimports=[],
             datas=[("public", "public"), ("licenses", "licenses")],
             excludes=excluded, noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="XianCalc", console=False,
          strip=False, upx=False, icon="Icon.icns" if mac else None)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="XianCalc")
if mac:
    app = BUNDLE(coll, name="XianCalc.app", icon="Icon.icns", version="0.4.0",
                 bundle_identifier="org.xiancalc.desktop",
                 info_plist={"CFBundleDisplayName":"弦算", "CFBundleVersion":"5",
                             "NSHumanReadableCopyright":"© 2026 XianCalc contributors",
                             "LSApplicationCategoryType":"public.app-category.education"})
