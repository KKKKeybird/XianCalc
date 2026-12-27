# 弦算 XianCalc

简体中文 · [English guide](#english)

免费开源的离线桌面数学计算器。用键盘书写分式、根号、积分和矩阵，查看精确值、近似值与相关分析。需要连续探索时，可把原式送入支持变量联动的工作台。

[下载安装包](https://github.com/KKKKeybird/XianCalc/releases/latest) · [构建和验证](https://github.com/KKKKeybird/XianCalc/actions/workflows/desktop.yml) · [反馈问题](https://github.com/KKKKeybird/XianCalc/issues) · [MIT 许可](LICENSE)

![经典查询，输入框与数学示例](docs/classic.png)

点击右上角的 **EN** 或 **中文** 即可切换语言，经典查询和工作台共用这一设置。首次启动默认中文，选择保存在本机的 `queries.json`。切换时保留输入和结果，两种界面均可输入中英文数学指令。系统原生菜单在下次启动时更新。

## 数学计算

[数学计算速查](docs/mathematics.md) 收录可直接粘贴的中英文算例，涵盖方程组、常微分方程、数值计算、多元微积分、线性代数、函数级数和概率统计。经典查询中切换至「文本」，试试 `solve x+y=3, x-y=1`、`y''+y=0, y(0)=1, y'(0)=0` 或 `Eigenvalues[{{2,1},{1,2}}]`。

## 经典查询

首次启动进入单栏查询。按 Enter 计算，Esc 取消。也可以点下方示例或用「LaTeX」粘贴公式。每次查询都独立求值，结果从上往下排列，整个页面不显示绘图面板。

- 多项式会尝试给出因式分解、零点、驻点与导数。积分、极限、级数和矩阵会展示对应的补充结果。
- 点复制图标可取出对应公式的 LaTeX。右上角可以修改查询数域和近似精度。
- 右上角的历史按钮可回看、删除最近 24 条成功查询。记录仅保存在本机，打开记录时按原数域和精度重算。
- 点击「添加到工作台」会复制原始表达式，并按工作台中已有的变量和数域重新计算。需要隔离变量时，先新建一个空白工作区。

![多项式查询报告](docs/report.png)

### 两种输入方式

- **公式**　连续输入 `1/2+1/3`、`x^12+1` 或 `x^-n`。分母和指数里需要加减时写成 `1/(2+3)`、`x^(n+1)`。空格离开当前层，Tab 和 Shift + Tab 在待填位置间跳转。输入 `sum` 后打 `oo` 填入无穷，按 Tab 输入通项。
- **文本**　点击「文本」，或把一整行纯文本粘贴到空查询框。先核对「解析为」中的公式，按 Enter 计算。可用 `求导 x^3`、`integrate sin(x) from 0 to pi`、`solve x^2 <= 4` 和 `sum x^n/n from n=1 to infinity`。支持固定的中英文写法，自由问句暂不支持。切回「公式」时会保留尚未完成的文本草稿，当前公式不变时可切回继续。
- **统计和组合**　`mean(1,2,3)`、`median(1,2,3)`、`variance(1,2,3)`、`stdev(1,2,3)` 的输入为有限实数，方差和标准差按总体计算。试试 `gcd(18,24)`、`lcm(18,24)` 或 `6 choose 2`。
- **不等式**　支持部分单变量实数不等式，保留显式分母带来的限制。可以连写如 `-1<2x+1<=5`。多变量和一般周期不等式暂不支持。

![文本查询与幂级数收敛域](docs/series.png)

## 交互工作台

点击顶部「工作台」切换。⌘/Ctrl + 1 和 ⌘/Ctrl + 2 可直接选择两种视图，应用会记住上次的选择。首次打开工作台时会载入一张可编辑的函数示例。

![函数和导数随参数联动](docs/preview.png)

1. 在「函数探索」示例中，试着将第 1 行的滑块从 3 拖到 1。紫色曲线是 f，绿色曲线是 f 的导数。第 4、5 行跟着重算。
2. 选中第 2 行，右侧「分析」查看导数、零点和驻点。行末菜单可在下方插入求导、不定积分或求零点的公式。点行号下的圆点显示或隐藏曲线。
3. 点左上角工作区名称，切到「示例 · 可去间断点」。a=2 时，f(2) 无定义，图上 (2,4) 是空心点。改为 a=3 后，f(2)=5，空心点移动至 (3,6)。图像可拖动、滚轮缩放、悬停读数。
4. 从同一菜单新建空白工作区。在公式框依次按下 1、/、3，会得到三分之一和十进制近似。用右箭头退出分母，再继续输入。点击「LaTeX」可以直接粘贴源码。

按 Enter 移至下一行，Shift + Enter 在下方插入。空行按退格可删除。右上角「?」提供可插入的例题。⌘/Ctrl 搭配 N、O、S、L 可分别新建、打开、另存和编辑 LaTeX。点击结果可复制 LaTeX。行末「冻结结果副本」保留当前值供比较，原行继续计算。

## 可用输入

下列示例可直接粘贴到 LaTeX 编辑窗口。每行一条表达式。

| 用途 | 示例 |
| --- | --- |
| 变量与函数 | `a=3`、`f(x)=x^3-ax`、`f'(x)`、`f(2)` |
| 精确值与近似值 | `0.1+0.2`、`\sqrt{8}`、`\sin(\pi/3)` |
| 多项式操作 | `factor(x^2-1)`、`expand((x+1)^3)` |
| 方程 | `x^2=4`、`solve(x^2+1,x)` |
| 微积分 | `\frac{d^2}{dx^2}\sin(x)`、`\int_0^1 x^2\,dx`、`\lim_{x\to0}\frac{\sin(x)}{x}` |
| 级数与展开 | `\sum_{n=1}^{\infty}\frac{1}{n^2}`、`series(\sin(x),x,0,6)` |
| 矩阵 | `A=[1,2;3,4]`、`det(A)`、`inv(A)`、`rank(A)`、`trace(A)`、`transpose(A)` |

## 函数级数

在经典查询中点击「换一组 → 函数级数」，或直接在 LaTeX 输入框中粘贴 `\sum_{n=1}^{+\infty}x^{-n}`。也可输入 `sum(x^(-n),n,1,oo)`。此例的和是 $1/(x-1)$，仅在 $|x|>1$ 时成立。$x=0$ 时通项无定义，$x=\pm1$ 时级数发散。

工作台中可以把它定义为 `f(x)=\sum_{n=1}^\infty x^{-n}`。代入、方程求解和绘图均使用收敛条件。经典查询还会显示公比与部分和。闭式在零点附近的展开是另一个级数，收敛范围与原级数不同。

常见幂级数、p 级数、部分阶乘和三角级数可独立判定收敛性。以 `sum(x^n/n,n,1,oo)` 为例，实数收敛区间为 $[-1,1)$，在 $-1$ 条件收敛，在 $1$ 发散。报告会在能确定时给出端点、收敛半径、判别依据和一致收敛范围。未求出闭式时保留求和符号，无法判定的情形仍需人工检验。

## 数学约定和边界

- 逐行使用前文定义。修改前文会重算后续内容。下文重新定义只影响该行之后。未定义的单字母函数记号如 g(x) 可能按 g 乘 x 解释，请先定义函数。使用单字母变量，e、i、π 为常量。多字母一般按连乘处理。分数、幂和参数建议显式分组。
- 左侧为单字母或一元函数名的等式默认按定义处理，可以通过行末菜单改为方程。优先对 x 求解，多变量建议用 solve 明确指定变量。方程的图像画左边减右边。当前采用弧度，ln 和 log 默认是自然对数，指定底数可写 log(8,2)。
- 默认实数，可切换复数。输入的有限小数按精确十进制数处理。近似值可设 3–100 位有效数字，显示位数不保证误差界。数值求根可指定实初值，数值积分需有限实区间。一般假设系统和形式化证明留在后续阶段。
- 支持常见数学 LaTeX 子集，暂不支持任意宏、多个自变量的函数定义、通用非线性方程组与通用隐式曲线。MathLive 可显示的语法比计算器可求值的语法多。遇到歧义先检查分组与计算结果。
- 保留显式分母和部分实函数的约束。原函数按成立区间理解。复杂参数条件、分支、奇点与反常积分仍需人工复核。图像为实数采样，可能漏掉细节和非多项式间断点。空心点识别主要针对低次多项式分母。
- 每个工作区最多 80 行，每行 1024 字符，最多叠加 10 条曲线。求导阶数上限 12，矩阵上限 10×10。整表计算超时 10 秒，分析和采样各 5 秒。遇到超时可编辑或删去耗时行再试。

## 本地数据

工作台输入会自动保存到最近工作区。经典查询的记录和偏好保存在同目录的 queries.json，不会写进工作区文件。切换前，用「另存为」将要保留的内容存成 .xian 文件，格式为 UTF-8 JSON。打开工作区会重新计算。仅打开可信来源的文件。自动保存位置如下。

- macOS　~/Library/Application Support/XianCalc/session.json
- Windows　%APPDATA%\XianCalc\session.json
- Linux　$XDG_DATA_HOME/xiancalc/session.json，默认 ~/.local/share/xiancalc/session.json

前端由 pywebview 在回环地址临时提供静态资源，公式计算通过本地进程通信。无需登录，运行时无需外网。macOS 和 Windows 包自带 Python，Linux 的 deb 包使用系统 Python、GTK 和 WebKit。仓库不包含第三方二进制文件，首次开发构建需下载依赖。

## 安装

- macOS Apple Silicon 用户下载 arm64 ZIP，解压后将 XianCalc.app 移至个人应用程序目录。当前采用临时签名，未经 Apple 公证，系统可能阻止启动。
- Windows x64 用户解压完整 ZIP，在解压目录内运行 XianCalc.exe，保留同目录的运行时文件。依赖 Microsoft Edge WebView2。
- 使用 Ubuntu 24.04 等满足依赖的 Linux 发行版时，可在下载目录执行 `sudo apt install ./XianCalc-*-linux.deb`，再从应用菜单打开弦算。

实际可用的安装包以 Release 所列文件为准。下载后可用 SHA256SUMS 核对文件完整性。

## 开发和构建

推荐 Python 3.13、uv、Node.js 和 npm。macOS 打包另需含 Swift 和 iconutil 的开发工具。Windows 使用系统 WebView2，Linux 需要 GTK、WebKitGTK 和 PyGObject 的依赖。各平台需在相应系统单独打包。具体可下载平台和验证范围见 [版本发布页](https://github.com/KKKKeybird/XianCalc/releases)。

在项目根目录执行下列命令。以下为 macOS/Linux 示例，环境、资源和编译文件放入系统临时目录。

```sh
export PYTHONDONTWRITEBYTECODE=1
VENV="$(mktemp -d)/venv"
uv venv --python 3.13 "$VENV"
uv pip install --python "$VENV/bin/python" -r requirements-dev.txt
"$VENV/bin/python" -m pytest -q
"$VENV/bin/python" scripts/build.py check
"$VENV/bin/python" scripts/build.py run
"$VENV/bin/python" scripts/build.py build
```

在 Linux 构建 deb 可使用 `python scripts/debian.py`，具体依赖见 [工作流](.github/workflows/desktop.yml)。打包脚本在输出中打印临时目录和 dist 路径。只需取走最终应用。macOS 可运行 XianCalc.app/Contents/MacOS/XianCalc --self-test，在独立临时工作区内执行原生窗口冒烟测试。macOS 构建默认仅本地临时签名。

测试界面时，另装 Playwright 与 Chromium，运行 scripts/build.py stage，将打印目录的 public 子目录传给 tests/ui_smoke.py。可用 CHROME_BIN 指定已安装的 Chromium 可执行文件。界面测试用受控浏览器桥接实际计算进程，检查外部请求、键入、菜单、参数、图像、精度、冻结和窄窗口。

## 设计资料

[产品需求](docs/requirements.md) · [架构设计](docs/architecture.md) · [开发计划](docs/roadmap.md) · [测试记录](docs/verification.md) · [MIT 许可](LICENSE)

采用 SymPy、mpmath、MathLive、KaTeX 字体、pywebview 和 PyInstaller。第三方组件保留各自的许可，打包时将许可说明随应用附带。

## English

XianCalc (弦算) is an offline desktop calculator for symbolic algebra, calculus, matrices and interactive graphs. Type a formula or paste LaTeX. Use a single query for a quick result, or move the expression into a workspace to explore how a parameter changes the answer.

[Download a build](https://github.com/KKKKeybird/XianCalc/releases/latest) · [Report a problem](https://github.com/KKKKeybird/XianCalc/issues) · [MIT license](LICENSE)

Click **EN** in the top bar to switch from the default Chinese interface to English. Click **中文** to switch back. Both views share the preference, saved locally in `queries.json`. Switching keeps your input and results. Native menus update on the next launch.

Select **Text** to preview a query like `sum x^n/n from n=1 to infinity` or `solve x^2 <= 4`. Press Enter to calculate. The offline parser recognizes a limited set of Chinese and English patterns. In **Formula** mode, use Tab to move between slots, Space to leave a fraction or exponent, and parentheses for grouped expressions such as `x^(n+1)`.

See the [math reference](docs/mathematics.md) for worked input examples, including systems, ordinary differential equations, multivariate calculus, eigenvectors, numerical methods and probability distributions.

### Try a moving discontinuity

Open **Workspace**, click the workspace name and choose **Example · Removable discontinuity**. At `a = 2` the graph has a hole at (2, 4). Change `a` to 3. Now `f(2) = 5` and the hole moves to (3, 6).

![Interactive workspace with a function and its derivative](docs/preview.png)

For a second example, open a blank workspace and enter each line separately.

```text
a=3
f(x)=x^3-ax
f'(x)
f(2)
```

Change the first line to `a=1`. The last result should change from 2 to 6. Press ⌘/Ctrl + 1 for independent queries or ⌘/Ctrl + 2 for the workspace. Try `factor(x^2-1)` or paste `\int_0^1 x^2\,dx` in the LaTeX editor.

### Installation and limits

Check the assets and SHA256SUMS for your release. On Apple Silicon, extract the arm64 ZIP and move XianCalc.app to Applications. The macOS build is ad hoc signed and lacks Apple notarization. On Windows x64, extract the entire ZIP and run XianCalc.exe with WebView2 installed. The Linux DEB uses system Python, GTK and WebKit.

Calculations run locally. Save workspaces as `.xian` files and open only trusted files. The default domain is real and angles use radians. The editor accepts a subset of LaTeX. Sampled plots can miss discontinuities. Check domains, singularities and parameter conditions independently.

[Back to the Chinese guide](#弦算-xiancalc)
