"""Stage and package only in a machine-local temporary directory."""

import argparse
import importlib.metadata
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd):
    subprocess.run([str(arg) for arg in args], check=True, cwd=cwd)


def stage(dest):
    for entry in ("main.py", "LICENSE", "package.json", "package-lock.json"):
        shutil.copy2(ROOT / entry, dest / entry)
    for name, target in (("ui", "public"), ("app", "app")):
        shutil.copytree(
            ROOT / name,
            dest / target,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    run(shutil.which("npm") or "npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", cwd=dest)
    vendor = dest / "public" / "vendor"
    vendor.mkdir(exist_ok=True)
    source = dest / "node_modules" / "mathlive"
    shutil.copytree(source / "fonts", vendor / "fonts", dirs_exist_ok=True)
    for f in ("mathlive.min.js", "mathlive-fonts.css", "mathlive-static.css", "LICENSE.txt"):
        shutil.copy2(source / f, vendor / f)
    notices = dest / "licenses"
    notices.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "docs" / "KaTeX-LICENSE.txt", notices)
    shutil.copy2(ROOT / "LICENSE", notices / "XianCalc.txt")
    shutil.copy2(ROOT / "docs" / "proxy-tools-NOTICE.txt", notices)
    for pkg in [
        "bottle",
        "sympy",
        "mpmath",
        "pywebview",
        "pyperclip",
        "proxy_tools",
        "pyobjc-framework-Cocoa",
        "pyobjc-framework-WebKit",
        "typing_extensions",
        "pythonnet",
    ]:
        try:
            dist = importlib.metadata.distribution(pkg)
        except importlib.metadata.PackageNotFoundError:
            continue
        for file in dist.files or ():
            if file.name.lower().startswith("license") and ".dist-info" in str(file):
                shutil.copy2(dist.locate_file(file), notices / (pkg + ".txt"))
                break
        else:
            (notices / (pkg + ".txt")).write_text(
                dist.metadata.get("Author", "") + "\n" + dist.metadata.get("License", "")
            )
    pylicense = Path(os.__file__).parent / "LICENSE.txt"
    if pylicense.exists():
        shutil.copy2(pylicense, notices / "Python.txt")


def build(dest):
    shutil.copy2(ROOT / "scripts/XianCalc.spec", dest / "XianCalc.spec")
    if sys.platform == "darwin":
        icons = dest / "XianCalc.iconset"
        icons.mkdir(exist_ok=True)
        run(
            "swift",
            "-module-cache-path",
            dest / "swiftmodules",
            ROOT / "scripts/Icon.swift",
            icons,
            cwd=dest,
        )
        if (
            not (dest / "Icon.icns").exists()
            or (ROOT / "scripts/Icon.swift").stat().st_mtime > (dest / "Icon.icns").stat().st_mtime
        ):
            run("iconutil", "-c", "icns", icons, "-o", dest / "Icon.icns", cwd=dest)
    run(sys.executable, "-m", "PyInstaller", "--noconfirm", "XianCalc.spec", cwd=dest)
    print("Built in", dest / "dist")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["run", "build", "stage", "check"])
    options = parser.parse_args()
    work = Path(tempfile.mkdtemp(prefix="xiancalc-"))
    print("Staging:", work, flush=True)
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYINSTALLER_CONFIG_DIR=str(work / "cache"))
    os.environ.setdefault("npm_config_cache", str(work / "npm"))
    stage(work)
    if options.action == "build":
        build(work)
    elif options.action in ("run", "check"):
        extra = ["--self-test"] if options.action == "check" else []
        run(sys.executable, work / "main.py", *extra, cwd=work)
