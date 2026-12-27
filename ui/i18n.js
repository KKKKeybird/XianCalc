'use strict';

const messages = {
  brand: ['弦算', 'XianCalc'],
  workspaceMenu: ['工作区菜单', 'Workspace menu'],
  autosave: ['工作区自动保存在本机', 'Workspaces are saved automatically on this device'],
  views: ['切换视图', 'Switch view'],
  classicShortcut: ['经典查询 · ⌘/Ctrl 1', 'Classic · ⌘/Ctrl 1'],
  classic: ['经典查询', 'Classic'],
  workShortcut: ['工作台 · ⌘/Ctrl 2', 'Workspace · ⌘/Ctrl 2'],
  workspace: ['工作台', 'Workspace'],
  history: ['查询历史', 'Query history'],
  settings: ['数学环境', 'Math settings'],
  real: ['实数', 'Real'],
  help: ['帮助与示例', 'Help and examples'],
  sidebar: ['显示或隐藏侧栏', 'Toggle sidebar'],
  textQuery: ['文本查询', 'Text query'],
  exampleInput: ['例如 sum x^n/n from n=1 to infinity', 'Try sum x^n/n from n=1 to infinity'],
  clearInput: ['清空输入', 'Clear input'],
  calculate: ['计算', 'Calculate'],
  submitShortcut: ['计算 · Enter', 'Calculate · Enter'],
  inputMode: ['输入方式', 'Input mode'],
  formula: ['公式', 'Formula'],
  text: ['文本', 'Text'],
  sourceShortcut: ['编辑 LaTeX · ⌘/Ctrl L', 'Edit LaTeX · ⌘/Ctrl L'],
  examples: ['示例', 'Examples'],
  moreExamples: ['换一组', 'More examples'],
  expressions: ['表达式', 'Expressions'],
  editRow: ['编辑当前行的 LaTeX 源码', 'Edit LaTeX for this row'],
  addRow: ['添加一行', 'Add a row'],
  add: ['添加', 'Add'],
  newExpression: ['新表达式', 'New expression'],
  cancel: ['取消', 'Cancel'],
  keyboard: ['数学键盘', 'Math keyboard'],
  resize: ['调整两栏宽度', 'Resize columns'],
  graph: ['图像', 'Graph'],
  analysis: ['分析', 'Analysis'],
  variables: ['变量', 'Variables'],
  hidePanel: ['收起面板', 'Hide panel'],
  canvas: ['函数图像，拖动平移，滚轮缩放', 'Function graph. Drag to pan and scroll to zoom.'],
  zoomIn: ['放大', 'Zoom in'],
  zoomOut: ['缩小', 'Zoom out'],
  resetView: ['重置坐标', 'Reset view'],
  functionAnalysis: ['函数分析', 'Function analysis'],
  allAnalysis: ['全部分析', 'Full analysis'],
  numerator: ['分子', 'Numerator'],
  denominator: ['分母', 'Denominator'],
  radical: ['根号内', 'Inside radical'],
  exponent: ['指数', 'Exponent'],
  bounds: ['上下限', 'Bounds'],
  parentheses: ['括号内', 'Inside parentheses'],
  exitLevel: ['空格退出当前层', 'Space to leave this level'],
  groupTerms: ['加减式请用括号', 'Use parentheses for sums and differences'],
  queryHint: [
    'Enter 计算　 / 输入分数　 ^ 输入指数　 Tab 跳至下一空位',
    'Enter to calculate　 / fraction　 ^ exponent　 Tab next slot',
  ],
  sheetHint: [
    'Enter 下一行　 Shift + Enter 插入行　 Tab 切换空位',
    'Enter next row　 Shift + Enter insert row　 Tab next slot',
  ],
  unsafePaste: [
    '粘贴内容过长或含不支持的命令',
    'The pasted text is too long or contains an unsupported command.',
  ],
  sum: ['求和', 'Sum'],
  integral: ['积分', 'Integral'],
  differentiate: ['求导', 'Differentiate'],
  limit: ['极限', 'Limit'],
  equation: ['方程', 'Equation'],
  matrix: ['矩阵', 'Matrix'],
  inequality: ['不等式', 'Inequality'],
  statistics: ['统计', 'Statistics'],
  textHint: [
    '输入一行算式，或点击模板修改　 Enter 计算',
    'Type an expression or edit a template. Press Enter to calculate.',
  ],
  parsing: ['正在识别…', 'Parsing…'],
  parseFailed: ['暂时无法识别输入', 'Could not parse this input.'],
  interpreted: ['解析为', 'Parsed as'],
  draftSaved: [
    '已保留未完成的文本，点「文本」可继续编辑',
    'Draft kept. Select Text to continue editing.',
  ],
  queryExpression: ['查询表达式', 'Query expression'],
  savePreferencesFailed: [
    '查询偏好未能保存到本机',
    'Could not save query preferences on this device.',
  ],
  polynomial: ['多项式', 'Polynomial'],
  definiteIntegral: ['定积分', 'Definite integral'],
  solve: ['解方程', 'Solve an equation'],
  series: ['级数', 'Series'],
  simplify: ['化简', 'Simplify'],
  higherDerivative: ['高阶导数', 'Higher derivative'],
  complexRoots: ['复数解', 'Complex roots'],
  radicals: ['根式', 'Radicals'],
  trig: ['三角函数', 'Trigonometry'],
  functionSeries: ['函数级数', 'Series of functions'],
  recent: ['最近查询', 'Recent queries'],
  allHistory: ['全部记录', 'View all'],
  complex: ['复数', 'Complex'],
  emptyHistory: [
    '还没有查询记录。计算成功后会在本机保留最近 24 条。',
    'No queries yet. Your last 24 successful queries will be stored on this device.',
  ],
  clearHistory: ['清空记录', 'Clear history'],
  clearHistoryTitle: ['清空查询历史', 'Clear query history'],
  clearHistoryConfirm: [
    '将移除本机上的所有查询记录，工作台内容会保留。',
    'This removes all query history on this device. Your workspace will be kept.',
  ],
  clear: ['清空', 'Clear'],
  deleteEntry: ['删除这条记录', 'Delete this entry'],
  cancelCalculation: ['取消计算', 'Cancel calculation'],
  cancelShortcut: ['取消计算 · Esc', 'Cancel calculation · Esc'],
  stopped: ['已停止计算。按 Enter 可重试。', 'Calculation stopped. Press Enter to retry.'],
  queryLimit: ['单次查询最多 1024 个字符。', 'A query can contain up to 1024 characters.'],
  calculating: ['正在计算…', 'Calculating…'],
  checkExpression: ['请检查表达式是否完整。', 'Check that the expression is complete.'],
  calculatingMore: ['正在计算更多结果…', 'Computing additional results…'],
  partialReport: [
    '已保留主要结果，附加分析未完成。',
    'The main result is available. Additional analysis did not finish.',
  ],
  copyLatex: ['复制 LaTeX', 'Copy LaTeX'],
  solutions: ['方程解', 'Solutions'],
  inequalitySet: ['不等式解集', 'Inequality solution set'],
  systemSolutions: ['方程组解集', 'System solutions'],
  odeSolution: ['微分方程解', 'Differential equation solution'],
  gradient: ['梯度', 'Gradient'],
  jacobian: ['雅可比矩阵', 'Jacobian'],
  hessian: ['海森矩阵', 'Hessian'],
  partialDerivative: ['偏导数', 'Partial derivative'],
  divergence: ['散度', 'Divergence'],
  curl: ['旋度', 'Curl'],
  laplacian: ['拉普拉斯算子', 'Laplacian'],
  linearSolutions: ['线性方程组解集', 'Linear system solutions'],
  eigenvalues: ['特征值', 'Eigenvalues'],
  eigenvectors: ['特征值与特征向量', 'Eigenvalues and eigenvectors'],
  charpoly: ['特征多项式', 'Characteristic polynomial'],
  nullspace: ['零空间基', 'Null space basis'],
  rref: ['行最简形', 'Reduced row echelon form'],
  realDomain: ['实数定义域', 'Real domain'],
  range: ['值域', 'Range'],
  minimum: ['最小值与最小值点', 'Minimum and minimizers'],
  maximum: ['最大值与最大值点', 'Maximum and maximizers'],
  stationary: ['驻点横坐标', 'Stationary points (x-coordinates)'],
  numericIntegral: ['数值积分', 'Numerical integral'],
  numericRoot: ['数值根', 'Numerical root'],
  leftLimit: ['左极限', 'Left-hand limit'],
  rightLimit: ['右极限', 'Right-hand limit'],
  laplace: ['拉普拉斯变换', 'Laplace transform'],
  inverseLaplace: ['逆拉普拉斯变换', 'Inverse Laplace transform'],
  apart: ['部分分式', 'Partial fractions'],
  derivative: ['导数', 'Derivative'],
  integralResult: ['积分结果', 'Integral'],
  sumResult: ['求和结果', 'Sum'],
  product: ['乘积', 'Product'],
  seriesExpansion: ['级数展开', 'Series expansion'],
  check: ['关系验证', 'Relation check'],
  result: ['结果', 'Result'],
  infiniteSum: ['无穷和', 'Infinite sum'],
  transfer: ['添加到工作台', 'Add to workspace'],
  workspaceFull: ['工作台已达 80 行上限', 'The workspace has reached its 80-row limit.'],
  transferred: [
    '已添加原式，按工作台的变量和数域重新计算',
    'Expression added. Recalculating with workspace variables and domain.',
  ],
  convergenceConditions: ['收敛条件', 'Convergence conditions'],
  conditions: ['成立条件', 'Conditions'],
  factor: ['因式分解', 'Factor'],
  expand: ['展开', 'Expand'],
  indefiniteIntegral: ['不定积分', 'Indefinite integral'],
  hole: ['空心点', 'Open point'],
  ok: ['确定', 'OK'],
  untitled: ['未命名工作区', 'Untitled workspace'],
  discontinuity: ['可去间断点', 'Removable discontinuity'],
  exploration: ['函数探索', 'Function explorer'],
  saving: ['保存中', 'Saving'],
  saved: ['已保存', 'Saved'],
  unsaved: ['未保存', 'Unsaved'],
  retry: ['重试', 'Retry'],
  cancelled: ['已取消计算', 'Calculation cancelled'],
  connectionFailed: ['无法连接计算进程', 'Could not connect to the calculation process.'],
  noAnalysis: ['未能求出更多结果', 'No further results found.'],
  plotHint: ['输入含 x 的表达式即可绘图', 'Enter an expression in x to plot it.'],
  noPlot: ['当前表达式无法绘图', 'Cannot plot this expression.'],
  rowLimit: ['已达 80 行上限', 'The maximum is 80 rows.'],
  curveLimit: ['最多同时绘制 10 条曲线', 'Display up to 10 curves at a time.'],
  rowMenu: ['表达式操作', 'Expression actions'],
  hideCurve: ['隐藏曲线', 'Hide curve'],
  showCurve: ['显示曲线', 'Show curve'],
  fillSlots: ['请填完空位', 'Fill in the empty slots'],
  copyResultLatex: ['复制结果 LaTeX', 'Copy result as LaTeX'],
  removeSnapshot: ['移除冻结副本', 'Remove snapshot'],
  copied: ['已复制 LaTeX', 'LaTeX copied'],
  copyFailed: ['无法访问剪贴板，请手动复制', 'Clipboard unavailable. Copy manually.'],
  editLatex: ['编辑 LaTeX', 'Edit LaTeX'],
  copyFormula: ['复制公式', 'Copy formula'],
  copyResult: ['复制结果', 'Copy result'],
  snapshot: ['冻结结果副本', 'Freeze a copy'],
  findZeros: ['求零点', 'Find zeros'],
  auto: ['自动识别', 'Auto-detect'],
  define: ['作为定义', 'Treat as definition'],
  asEquation: ['作为方程', 'Treat as equation'],
  hideSlider: ['隐藏滑块', 'Hide slider'],
  showSlider: ['显示滑块', 'Show slider'],
  insertBelow: ['在下方插入', 'Insert below'],
  deleteRow: ['删除此行', 'Delete row'],
  apply: ['应用', 'Apply'],
  unsupported: ['不支持此命令', 'Unsupported command'],
  currentExpression: ['当前表达式', 'Current expression'],
  approximation: ['数值近似', 'Approximation'],
  exact: ['精确结果', 'Exact result'],
  analyzing: ['正在分析…', 'Analyzing…'],
  selectExpression: ['选择表达式查看结果', 'Select an expression to see results.'],
  calculationResult: ['计算结果', 'Calculation result'],
  defineHint: [
    '输入 a=2 或 f(x)=x² 来定义变量和函数。',
    'Enter a=2 or f(x)=x² to define a variable or function.',
  ],
  switchWorkspace: ['切换工作区', 'Switch workspace'],
  replaceWarning: [
    '当前内容将被替换。需要保留的话，请先将当前工作区另存为文件。',
    'This replaces the current workspace. Save a copy first if you want to keep it.',
  ],
  continue: ['继续', 'Continue'],
  renameWorkspace: ['重命名工作区', 'Rename workspace'],
  fileSaved: ['工作区已保存到文件', 'Workspace saved to file'],
  saveFailed: [
    '保存失败，请检查文件权限或公式长度',
    'Save failed. Check file permissions and formula length.',
  ],
  invalidFile: ['文件无效或版本不兼容', 'Invalid file or incompatible version'],
  realOption: ['实数 ℝ', 'Real ℝ'],
  complexOption: ['复数 ℂ', 'Complex ℂ'],
  domainSetting: ['默认变量和方程数域', 'Domain for variables and equations'],
  digitsSetting: ['近似值有效数字', 'Significant digits'],
  classicSettings: [
    '查询使用弧度。此处的设置只影响经典查询。',
    'Angles are in radians. These settings apply only to Classic.',
  ],
  workspaceSettings: [
    '使用弧度。切换数域会重新计算所有表达式，图像仅展示实值部分。',
    'Angles are in radians. Changing the domain recalculates all rows. Graphs show only real values.',
  ],
  classicHelp: [
    '按 Enter 提交单次查询。空格或右箭头离开当前层，Tab 跳至下一个空位。分母与指数内的加减请用括号。Esc 取消计算。经典查询不会读取工作台中的变量。可用 ⌘/Ctrl + 1 或 2 切换视图。',
    'Press Enter to calculate or Esc to cancel. Space or Right exits the current level. Tab moves to the next slot. Group sums and differences in denominators and exponents with parentheses. Classic ignores workspace variables. Use ⌘/Ctrl + 1 or 2 to switch views.',
  ],
  workspaceHelp: [
    '按 Enter 进入下一行，Shift + Enter 插入一行。点彩色圆点切换曲线，点行末菜单可添加滑块、切换等号含义或冻结结果副本。',
    'Enter moves to the next row. Shift + Enter inserts a row. Use the colored dots to toggle curves. Open a row menu to add a slider, change the meaning of an equals sign or freeze a copy of a result.',
  ],
  textHelp: [
    '切到「文本」可输入 sum x^n/n from n=1 to infinity、求导 x^3、solve x^2 <= 4、6 choose 2、gcd(18,24)。mean、median、variance 和 stdev 接受逗号分隔的数字，方差和标准差按总体计算。',
    'In Text mode try sum x^n/n from n=1 to infinity, differentiate x^3, solve x^2 <= 4, 6 choose 2 or gcd(18,24). Use comma-separated numbers for mean, median, variance and stdev. Variance and standard deviation use the population formulas.',
  ],
  calculateExample: ['点击示例直接计算', 'Select an example to calculate'],
  insertExample: ['点击示例，插入当前行下方', 'Select an example to insert below the current row'],
  endpoints: ['幂级数与端点', 'Power series and endpoints'],
  determinant: ['行列式', 'Determinant'],
  system: ['方程组', 'System of equations'],
  ode: ['微分方程', 'Differential equation'],
  chain: ['连写不等式', 'Chained inequality'],
  mixed: ['混合偏导数', 'Mixed partial derivative'],
  findRoot: ['数值求根', 'Numerical root finding'],
  intervalMax: ['区间最大值', 'Maximum on an interval'],
  binomial: ['二项分布', 'Binomial distribution'],
  taylor: ['泰勒展开', 'Taylor expansion'],
  mathHelp: [
    '逐行引用上文，变量名为单字母。e、i、π 为常量，ln 和 log 默认为自然对数。建议明确使用括号。支持常用 LaTeX 数学子集。',
    'Rows can refer to earlier definitions. Variables use single letters. The constants are e, i and π. Both ln and log default to natural logarithms. Use parentheses for clarity. Common mathematical LaTeX is supported.',
  ],
  about: [
    '弦算 XianCalc · 0.5.0　离线计算 · SymPy / MathLive',
    'XianCalc · 0.5.0　Offline calculation · SymPy / MathLive',
  ],
  helpTitle: ['使用帮助', 'Help'],
  newWorkspace: ['新建工作区', 'New workspace'],
  open: ['打开文件…', 'Open file…'],
  saveAs: ['另存为…', 'Save as…'],
  rename: ['重命名', 'Rename'],
  demoFunction: ['示例 · 函数探索', 'Example · Function explorer'],
  demoHole: ['示例 · 可去间断点', 'Example · Removable discontinuity'],
  fraction: ['分数', 'Fraction'],
  square: ['平方', 'Square'],
  squareRoot: ['根号', 'Square root'],
  power: ['幂', 'Power'],
  pi: ['圆周率', 'Pi'],
  sine: ['正弦', 'Sine'],
  infinity: ['无穷', 'Infinity'],
  language: ['切换至英文', 'Switch to Chinese'],
  switchLabel: ['EN', '中文'],
  digits: ['{0} 位', '{0} digits'],
  slots: [
    '还有 {0} 个空位  ·  Tab 下一项，Shift + Tab 上一项',
    'Slots left: {0}  ·  Tab next, Shift + Tab previous',
  ],
  exampleTitle: ['计算{0}示例', 'Calculate example · {0}'],
  historyCount: ['仅保存在本机 · {0} 条', 'Stored locally · {0}'],
  expression: ['表达式 {0}', 'Expression {0}'],
  rowActions: ['第 {0} 行操作', 'Actions for row {0}'],
  row: ['第 {0} 行', 'Row {0}'],
  placeholder: ['输入数学表达式…', 'Enter a math expression…'],
  close: ['关闭', 'Close'],
};

let language = 'zh-CN';

function t(key, ...args) {
  const template = messages[key][language === 'en' ? 1 : 0];
  return template.replace(/\{(\d+)\}/g, (_, i) => args[i]);
}

// Resolve at display time, including replies that arrive after a language change.
function tr(key, ...args) {
  return () => t(key, ...args);
}
function resultText(record, field) {
  if (!record?.[field]) return '';
  if (typeof record[field] === 'function') return record[field];
  return () => (language === 'en' && record[field + 'En']) || record[field];
}

// Bind only the text node or attribute we own. Updating a label must leave
// sibling icons, MathLive instances, selections and event listeners intact.
const bindings = new WeakMap();
function bind(el, property, update) {
  if (!bindings.has(el)) {
    bindings.set(el, new Map());
    el.dataset.localized = '';
  }
  bindings.get(el).set(property, update);
  update();
}
function setText(el, value) {
  if (typeof value !== 'function') {
    bindings.get(el)?.delete('text');
    el.textContent = value;
    return;
  }
  const node = document.createTextNode('');
  el.replaceChildren(node);
  bind(el, 'text', () => (node.data = value()));
}
function attr(el, name, value) {
  bind(el, name, () => el.setAttribute(name, value()));
}
function tooltip(el, value) {
  attr(el, 'title', value);
  attr(el, 'aria-label', value);
}
function setLanguage(code) {
  language = code === 'en' ? 'en' : 'zh-CN';
  document.documentElement.lang = language;
  // MathLive 0.111.4 indexes its locale dictionary by lower-case tags.
  MathfieldElement.locale = language.toLowerCase();
  for (const el of document.querySelectorAll('[data-localized]')) {
    for (const update of bindings.get(el).values()) update();
  }
}

function initLanguage(code) {
  setLanguage(code);
  attr(document.getElementById('formula'), 'data-hint', tr('placeholder'));
  for (const el of document.querySelectorAll('[data-i18n]')) setText(el, tr(el.dataset.i18n));
  for (const name of ['title', 'aria-label', 'placeholder']) {
    const key = 'data-i18n-' + name;
    for (const el of document.querySelectorAll('[' + key + ']'))
      attr(el, name, tr(el.getAttribute(key)));
  }
}
