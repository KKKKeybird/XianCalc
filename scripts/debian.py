"""Build a pure Python desktop package with a system GTK/WebKit runtime."""

import importlib.metadata
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from build import ROOT, stage

CONTROL = """Package: xiancalc
Version: 0.2.0
Architecture: all
Maintainer: XianCalc contributors <85860208+KKKKeybird@users.noreply.github.com>
Section: education
Priority: optional
Depends: python3 (>= 3.11), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-webkit2-4.1, xclip
Homepage: https://github.com/KKKKeybird/XianCalc
Description: Offline symbolic math calculator and interactive worksheet
 Single-query math reports, exact computation and interactive plotting.
"""
DESKTOP = """[Desktop Entry]
Type=Application
Name=XianCalc
Name[zh_CN]=弦算
Exec=xiancalc
Icon=xiancalc
Categories=Education;Science;Math;
Terminal=false
"""


def put(path, text, mode=0o644):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(mode)


def package(dest):
    stage(dest)
    tree = dest / "package"
    target = tree / "usr/lib/xiancalc"
    target.mkdir(parents=True)
    for name in ["app", "public", "licenses"]:
        shutil.copytree(dest / name, target / name)
    shutil.copy2(dest / "main.py", target / "main.py")
    # Copy only the runtime files of the pure-Python dependencies in the build
    # environment. GI and shared libraries stay under the OS package manager.
    for name in [
        "sympy",
        "mpmath",
        "pywebview",
        "bottle",
        "typing_extensions",
        "pyperclip",
        "proxy_tools",
    ]:
        package = importlib.metadata.distribution(name)
        for file in package.files or []:
            if ".." in file.parts or "__pycache__" in file.parts or file.suffix == ".pyc":
                continue
            # Only exclude the Windows/Android binaries at the top level.
            # webview/js/lib is part of the bootstrap script even on GTK.
            if file.parts[:2] == ("webview", "lib"):
                continue
            if "tests" in file.parts and file.parts[0] in {"sympy", "mpmath"}:
                continue
            source = Path(package.locate_file(file))
            if not source.is_file():
                continue
            if source.suffix in {".so", ".dll", ".dylib"}:
                raise RuntimeError("Unexpected native dependency")
            path = target / "vendor" / file
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, path)
    bridge = target / "vendor/webview/js"
    for script in ("api.js", "finish.js", "lib/polyfill.js", "lib/dom_json.js"):
        if not (bridge / script).is_file():
            raise RuntimeError(f"Missing pywebview script: {script}")
    put(tree / "DEBIAN/control", CONTROL)
    put(
        tree / "usr/bin/xiancalc",
        '#!/bin/sh\nexport PYTHONPATH=/usr/lib/xiancalc/vendor\nexec /usr/bin/python3 -sB /usr/lib/xiancalc/main.py "$@"\n',
        0o755,
    )
    put(tree / "usr/share/applications/xiancalc.desktop", DESKTOP)
    put(tree / "usr/share/doc/xiancalc/copyright", (ROOT / "LICENSE").read_text())
    icon = tree / "usr/share/icons/hicolor/scalable/apps/xiancalc.svg"
    icon.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(ROOT / "scripts/xiancalc.svg", icon)
    artifact = dest / "dist/XianCalc-0.2.0-linux.deb"
    artifact.parent.mkdir(exist_ok=True)
    subprocess.run(["dpkg-deb", "--root-owner-group", "--build", tree, artifact], check=True)
    print(artifact)


if __name__ == "__main__":
    os.umask(0o022)
    package(Path(tempfile.mkdtemp(prefix="xiancalc-deb-")))
