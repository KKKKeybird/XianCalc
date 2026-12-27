'use strict';
window.addEventListener('error', (e) => (window.xianError = e.message));
window.addEventListener('unhandledrejection', (e) => (window.xianError = String(e.reason)));
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const make = (tag, cls = '', text = '') => {
  const el = document.createElement(tag);
  el.className = cls;
  el.textContent = text;
  return el;
};
const paths = {
  search: 'M18 10A8 8 0 1 1 2 10A8 8 0 0 1 18 10M16 16L22 22',
  history: 'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2',
  layout: 'M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1M3 9h18M11 9v11',
  forward: 'M4 12h16m-7-7 7 7-7 7',
  upRight: 'M6 18 18 6M6 6h12v12',
  swap: 'M2 11a10 10 0 0 1 17-6l2 3m0-5v5h-5M22 13a10 10 0 0 1-17 6l-2-3m0 5v-5h5',
  stop: 'M6 6h12v12H6z',

  down: 'm6 9 6 6 6-6',
  right: 'm9 6 6 6-6 6',
  plus: 'M5 12h14M12 5v14',
  minus: 'M5 12h14',
  close: 'M6 6l12 12M6 18 18 6',
  help: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M9 9a3 3 0 1 1 4.5 2.6c-1 .55-1.5 1-1.5 2.4M12 17h.01',
  panel: 'M5 4h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V6q0-2 2-2M14 4v16',
  code: 'm7 7-5 5 5 5M17 7l5 5-5 5M14 4l-4 16',
  check: 'm5 12 4 4L19 6',
  plot: 'M3 3v17h18M6 15c5 0 5-13 9-8s3 6 6 4',
  analytic: 'M5 20V9m7 11V4m7 16v-7',
  vars: 'M3 8h18M6 15h12',
  keyboard:
    'M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2M6 9h.1M10 9h.1M14 9h.1M18 9h.1M6 12h.1M10 12h.1M14 12h.1M18 12h.1M8 15.5h8',
  home: 'm3 11 9-8 9 8v10h-6v-7H9v7H3z',
  more: 'M5 12h.01M12 12h.01M19 12h.01',
  copy: 'M9 9h11v12H9zM5 15H3V3h11v2',
  open: 'M3 18V5h7l2 3h9v3M3 19l3-8h16l-3 8z',
  save: 'M4 3h12l5 5v13H3V3h1M8 3v6h8V3M8 21v-8h8v8',
  edit: 'm4 16 13-13 4 4L8 20l-5 1zM14 6l4 4',
  trash: 'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7',
  lock: 'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 15v2',
  file: 'M5 3h9l5 5v13H5zM14 3v5h5M9 13h6M9 17h4',
  calc: 'M4 4h16v16H4zM7 9h10M8 15h1m5 0h2',
};
function icon(id) {
  const i = make('i');
  i.innerHTML =
    '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' +
    (id === 'more' ? 3.5 : 1.8) +
    '" stroke-linecap="round" stroke-linejoin="round"><path d="' +
    paths[id] +
    '"/></svg>';
  return i;
}
$$('[data-i]').forEach((n) => n.replaceWith(icon(n.dataset.i)));
function btn(text, action, id, cls = '') {
  const b = make('button', cls, text);
  if (id) b.prepend(icon(id));
  b.onclick = action;
  return b;
}
function math(latex) {
  const el = make('span', 'math');
  if (
    !latex ||
    /\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)/i.test(latex)
  )
    return el;
  try {
    el.innerHTML = MathLive.convertLatexToMarkup(latex);
  } catch {
    el.textContent = latex;
  }
  return el;
}
let toastTimer;
function toast(text) {
  clearTimeout(toastTimer);
  $('#toast').textContent = text;
  $('#toast').hidden = false;
  toastTimer = setTimeout(() => ($('#toast').hidden = true), 2600);
}
function popup(anchor, options) {
  const menu = $('#popover');
  menu.replaceChildren();
  options.forEach((opt) => {
    if (!opt) {
      menu.append(make('hr'));
      return;
    }
    const [title, id, fn, cls] = opt;
    const b = btn(
      title,
      (e) => {
        e.stopPropagation();
        menu.hidden = true;
        fn();
      },
      id,
      cls,
    );
    menu.append(b);
  });
  menu.hidden = false;
  const r = anchor.getBoundingClientRect();
  menu.style.left = Math.max(8, Math.min(innerWidth - menu.offsetWidth - 8, r.left)) + 'px';
  menu.style.top =
    (r.bottom + menu.offsetHeight + 10 > innerHeight
      ? Math.max(4, r.top - menu.offsetHeight - 5)
      : r.bottom + 5) + 'px';
}
document.addEventListener('pointerdown', (e) => {
  if (!$('#popover').contains(e.target)) $('#popover').hidden = true;
});
function modal(title, body, confirm, yes = '确定') {
  const d = $('#dialog'),
    box = $('#inside');
  const head = make('div', 'modal-head');
  head.append(
    make('h2', '', title),
    btn('', () => d.close(), 'close', 'icon'),
  );
  box.replaceChildren(head, body);
  if (confirm) {
    const controls = make('div', 'controls');
    controls.append(
      btn('取消', () => d.close()),
      btn(
        yes,
        () => {
          if (confirm() !== false) d.close();
        },
        null,
        'primary',
      ),
    );
    box.append(controls);
  }
  if (!d.open) d.showModal();
}
$('#dialog').onclick = (e) => {
  if (e.target === $('#dialog')) $('#dialog').close();
};
const palette = ['#5849e8', '#0d9889', '#e07839', '#bf4b94', '#3977cd', '#80a130'];
function item(latex = '', extras = {}) {
  return { latex, mode: 'auto', ...extras };
}
function blank() {
  return { name: '未命名工作区', version: 1, digits: 12, domain: 'real', active: 0, items: [item()] };
}
function demo(hole = false) {
  const d = blank();
  d.name = hole ? '可去间断点' : '函数探索';
  d.active = 1;
  d.items = [
    item(hole ? 'a=2' : 'a=3', { slider: true }),
    item(hole ? 'f(x)=\\frac{x^2-a^2}{x-a}' : 'f(x)=x^3-ax', { pinned: true, color: 0 }),
    item("f'(x)", { pinned: !hole, color: 1 }),
    item(hole ? 'f(2)' : 'f(\\sqrt{2})'),
    item('\\int_0^1 f(x)\\,dx'),
  ];
  return d;
}
let classic,
  api,
  doc,
  fields = [],
  results = [],
  cards = [],
  plot,
  activeTab = 'graph';
let seq = 0,
  generation = 0,
  analysisId = 0,
  graphId = 0,
  revision = Date.now();
let debounce,
  saving,
  analyzing = false,
  running = false,
  dirty = false,
  saved = true;
const current = () => doc.items[doc.active];
const output = () => results[doc.active] || {};
const color = (i) => palette[doc.items[i]?.color ?? i % palette.length];
function title() {
  $('#title').textContent = doc.name;
  const target = classic.visible ? classic.settings : doc;
  $('#domain').textContent = target.domain === 'real' ? '实数' : '复数';
  $('#digits').textContent = target.digits + ' 位';
}
function persist() {
  saved = false;
  revision++;
  clearTimeout(saving);
  $('#saveState').textContent = '保存中';
  const rev = revision;
  saving = setTimeout(async () => {
    try {
      await api.autosave(doc, rev);
      if (rev === revision) {
        saved = true;
        $('#saveState').replaceChildren(icon('check'), '已保存');
      }
    } catch {
      $('#saveState').textContent = '未保存';
    }
  }, 150);
}
function setDoc(d, saveDoc = true) {
  doc = d;
  doc.active = Math.max(0, Math.min(doc.items.length - 1, Number.isInteger(d.active) ? d.active : 0));
  results = [];
  cards = [];
  plot.curves = [];
  plot.view = d.name === '可去间断点' ? { x: 0, y: 1.5, span: 14 } : { x: 0, y: 0, span: 11 };
  plot.draw();
  title();
  renderRows();
  select(doc.active, false);
  schedule(0, saveDoc);
}
function schedule(wait = 180, saveDoc = true) {
  generation++;
  analysisId++;
  graphId++;
  dirty = true;
  clearTimeout(debounce);
  if (running || analyzing) api.cancel(seq);
  analyzing = false;
  document.body.classList.add('pending-view');
  if (saveDoc) persist();
  else if (saved) $('#saveState').replaceChildren(icon('check'), '已保存');
  $('#sheet').classList.add('pending');
  debounce = setTimeout(calculate, wait);
}
function status(message = '', cancel = true) {
  $('#status').hidden = !message;
  $('#status span').textContent = message;
  $('#stop').textContent = cancel ? '取消' : '重试';
  $('#stop').onclick = () => {
    if (!cancel) {
      schedule(0);
      return;
    }
    api.cancel(seq);
    generation++;
    running = false;
    dirty = true;
    status('已取消计算', false);
  };
}
function request(action, options = {}) {
  return api
    .calculate({
      action,
      seq: ++seq,
      items: doc.items.map(({ latex, mode }) => ({ latex, mode })),
      digits: doc.digits,
      domain: doc.domain,
      ...options,
    })
    .catch(() => ({ error: '无法连接计算进程' }));
}
async function calculate() {
  const id = generation;
  running = true;
  const spin = setTimeout(() => {
    if (id === generation) status('正在计算…');
  }, 450);
  const reply = await request('calc');
  clearTimeout(spin);
  if (id !== generation) return;
  running = false;
  if (!reply.rows) {
    status(reply.error || '已取消计算', false);
    return;
  }
  status();
  dirty = false;
  results = reply.rows;
  $('#sheet').classList.remove('pending');
  document.body.classList.remove('pending-view');
  results.forEach(showResult);
  if (fields[doc.active]?.mf === document.activeElement)
    fields[doc.active].row.scrollIntoView({ block: 'nearest' });
  vars();
  updateGraph();
  analyze();
}
async function analyze() {
  if (classic?.visible) return;
  const id = ++analysisId;
  cards = [];
  renderAnalysis();
  if ((!output().axis && !output().infiniteSum) || dirty) return;
  analyzing = true;
  const reply = await request('analyze', { index: doc.active });
  if (id !== analysisId) return;
  analyzing = false;
  cards = reply.cards || [];
  renderAnalysis(reply.error || (!cards.length ? '未能求出更多结果' : ''));
}
function plotted() {
  const indices = results.map((r, i) => (r.axis && doc.items[i]?.pinned ? i : -1)).filter((i) => i >= 0);
  if (output().axis && !current().hidden && !indices.includes(doc.active)) indices.push(doc.active);
  return indices.slice(0, 10);
}
async function updateGraph() {
  if (dirty || !doc || classic?.visible) return;
  const id = ++graphId,
    indices = plotted();
  paintDots();
  const legend = $('#legend');
  legend.replaceChildren();
  for (const i of indices) {
    const b = btn('', () => {
      select(i);
      fields[i].row.scrollIntoView({ block: 'nearest' });
    });
    const line = make('b', 'line');
    line.style.background = color(i);
    const r = results[i];
    b.append(line, math(r.kind === 'equation' ? 'y=' + r.graph : doc.items[i].latex));
    legend.append(b);
  }
  const hint = $('#plotHint');
  hint.hidden = !!indices.length;
  if (!indices.length) {
    hint.textContent = '输入含 x 的表达式即可绘图';
    plot.curves = [];
    plot.draw();
    return;
  }
  const reply = await request('plot', { indices, ...plot.range });
  if (id !== graphId) return;
  plot.curves = (reply.curves || []).map((c) => ({ ...c, color: color(c.index) }));
  if (!plot.curves.length) {
    hint.hidden = false;
    hint.textContent = reply.error || '当前表达式无法绘图';
  }
  plot.draw();
}
function select(i, analyzeNow = true) {
  const changed = doc.active !== i;
  doc.active = i;
  fields.forEach((f, k) => f.row.classList.toggle('selected', i === k));
  if (changed && analyzeNow && !dirty) {
    updateGraph();
    analyze();
  }
}
function focusRow(i) {
  select(i);
  fields[i].mf.focus();
  fields[i].row.scrollIntoView({ block: 'nearest' });
}
function add(latex = '', after = doc.items.length - 1) {
  if (doc.items.length >= 80) return toast('已达 80 行上限');
  doc.items.splice(after + 1, 0, item(latex));
  doc.active = after + 1;
  renderRows();
  schedule(0);
  requestAnimationFrame(() => focusRow(doc.active));
}
function remove(i) {
  if (doc.items.length === 1) doc.items = [item()];
  else doc.items.splice(i, 1);
  doc.active = Math.max(0, i - 1);
  renderRows();
  schedule(0);
  focusRow(doc.active);
}
function configureField(mf) {
  mf.mathVirtualKeyboardPolicy = 'manual';
  mf.smartFence = true;
  mf.smartMode = false;
  const shortcuts = {
    ...mf.inlineShortcuts,
    log: '\\log',
    diff: '\\operatorname{diff}',
    lim: '\\lim_{x\\to #?}#?',
    sum: '\\sum_{n=1}^{#?}#?',
    oo: '\\infty',
  };
  for (const key of ['iff', 'xx', 'ch', 'sh', 'th']) delete shortcuts[key];
  mf.inlineShortcuts = shortcuts;
  attachEditor(mf);
}
function renderRows() {
  const root = $('#rows');
  root.replaceChildren();
  fields = [];
  doc.items.forEach((r, i) => {
    const row = make('div', 'row');
    root.append(row);
    const index = make('span', 'index', String(i + 1));
    const dot = btn(
      '',
      (e) => {
        e.stopPropagation();
        r.pinned = !plotted().includes(i);
        r.hidden = !r.pinned;
        if (r.pinned && plotted().length === 10 && !plotted().includes(i)) {
          r.pinned = false;
          return toast('最多同时绘制 10 条曲线');
        }
        updateGraph();
        paintDots();
        persist();
      },
      null,
      'dot',
    );
    dot.hidden = true;
    const side = make('div', 'side');
    side.append(index, dot);
    const center = make('div', 'center');
    const mf = new MathfieldElement();
    mf.setAttribute('aria-label', '表达式 ' + (i + 1));
    mf.setAttribute('placeholder', '\\text{输入数学表达式…}');
    mf.setValue(r.latex, { silenceNotifications: true });
    const answer = make('div', 'answer'),
      slider = make('div', 'slider');
    const more = btn(
      '',
      (e) => {
        e.stopPropagation();
        select(i);
        rowMenu(more, i);
      },
      'more',
      'icon more',
    );
    more.title = '表达式操作';
    more.setAttribute('aria-label', '第 ' + (i + 1) + ' 行操作');
    center.append(mf, answer, slider);
    row.append(side, center, more);
    configureField(mf);
    fields.push({ row, mf, answer, dot, slider });
    mf.addEventListener('focus', () => select(i));
    row.onclick = (e) => {
      if (!e.target.closest('button, input, math-field')) focusRow(i);
    };
    mf.addEventListener('input', () => {
      r.latex = mf.value;
      select(i, false);
      schedule();
    });
    mf.addEventListener(
      'keydown',
      (e) => {
        if (e.isComposing) return;
        if (e.key === 'Enter' && !mf.value.includes('\\begin{')) {
          e.preventDefault();
          e.stopImmediatePropagation();
          if (e.metaKey || e.ctrlKey) schedule(0);
          else if (i + 1 < fields.length && !e.shiftKey) focusRow(i + 1);
          else add('', i);
        } else if (e.key === 'Backspace' && !mf.value && fields.length > 1) {
          e.preventDefault();
          e.stopImmediatePropagation();
          remove(i);
        }
      },
      true,
    );
  });
  select(doc.active, false);
}
function paintDots() {
  const shown = plotted();
  fields.forEach(({ dot }, i) => {
    dot.hidden = !results[i]?.axis;
    dot.style.setProperty('--curve', color(i));
    dot.classList.toggle('on', shown.includes(i));
    dot.title = shown.includes(i) ? '隐藏曲线' : '显示曲线';
  });
}
function showResult(r, i) {
  const { answer, slider, mf } = fields[i],
    d = doc.items[i];
  answer.replaceChildren();
  if (r.error)
    answer.append(
      d.latex.includes('\\placeholder')
        ? make('span', 'note', '请填完空位')
        : make('span', 'error', r.error),
    );
  else if (r.text) answer.append(make('span', 'note', r.text));
  else if (r.exact) {
    const redundant =
      (r.kind === 'variable' || r.kind === 'function') &&
      d.latex
        .split(/=|\\coloneqq?/)
        .pop()
        .replace(/\s|[{}]/g, '') === r.exact.replace(/\s|[{}]/g, '');
    if (!redundant) {
      const b = btn(
        '',
        () => copy(r.exact + (r.guards ? ',\\quad ' + r.guards : '')),
        null,
        'answer-value',
      );
      b.title = '复制结果 LaTeX';
      b.append(math((r.kind === 'equation' ? '' : '=\\;') + r.exact));
      answer.append(b);
    }
    if (r.approx) answer.append(math('\\approx\\;' + r.approx));
    if (r.guards) answer.append(math(r.guards));
    if (r.note) answer.append(make('span', 'note', r.note));
  }
  if (d.snapshot) {
    const badge = btn(
      '',
      () => {
        delete d.snapshot;
        showResult(r, i);
        persist();
      },
      'lock',
      'snapshot',
    );
    badge.title = '移除冻结副本';
    badge.append(math(d.snapshot));
    answer.append(badge);
  }
  if (
    r.kind === 'variable' &&
    d.slider &&
    !r.axis &&
    /^-?\d+(\.\d+)?$/.test(
      d.latex
        .split(/=|\\coloneqq?/)
        .pop()
        .trim(),
    )
  ) {
    const val = Number(d.latex.split(/=|\\coloneqq?/).pop());
    if (!slider.children.length) {
      const range = make('input');
      range.type = 'range';
      range.step = '.1';
      const bound = Math.max(5, Math.ceil(Math.abs(val)));
      range.min = -bound;
      range.max = bound;
      slider.append(make('small', '', String(-bound)), range, make('small', '', String(bound)));
      range.oninput = () => {
        range.style.setProperty(
          '--fill',
          ((range.value - range.min) / (range.max - range.min)) * 100 + '%',
        );
        d.latex = r.label + '=' + range.value;
        mf.setValue(d.latex, { silenceNotifications: true });
        schedule(65);
      };
    }
    const input = slider.querySelector('input');
    if (Math.abs(val) > Number(input.max)) {
      input.max = Math.ceil(Math.abs(val));
      input.min = -input.max;
      slider.firstChild.textContent = input.min;
      slider.lastChild.textContent = input.max;
    }
    input.value = val;
    input.style.setProperty('--fill', ((val - input.min) / (input.max - input.min)) * 100 + '%');
  } else slider.replaceChildren();
  if (i === results.length - 1) paintDots();
}

async function copy(text) {
  try {
    await api.copy(text);
    toast('已复制 LaTeX');
  } catch {
    toast('无法访问剪贴板，请手动复制');
  }
}
function rowMenu(anchor, i) {
  const r = doc.items[i],
    v = results[i] || {};
  const mode = (id) => {
    r.mode = id;
    schedule(0);
  };
  const opts = [
    ['编辑 LaTeX', 'code', source],
    ['复制公式', 'copy', () => copy(r.latex)],
  ];
  if (v.exact && !dirty) {
    opts.push(['复制结果', 'copy', () => copy(v.exact)]);
    opts.push([
      r.snapshot ? '移除冻结副本' : '冻结结果副本',
      'lock',
      () => {
        if (r.snapshot) delete r.snapshot;
        else r.snapshot = v.exact + (v.guards ? '\\quad ' + v.guards : '');
        showResult(v, i);
        persist();
      },
    ]);
  }
  if (v.axis && v.kind !== 'equation' && v.kind !== 'int' && !dirty) {
    const x = v.axis,
      expr = v.kind === 'function' ? v.label : v.kind === 'variable' ? v.label : r.latex;
    opts.push(
      null,
      ['求导', 'analytic', () => add('\\frac{d}{d' + x + '}\\left(' + expr + '\\right)', i)],
      ['不定积分', 'calc', () => add('\\int \\left(' + expr + '\\right)\\,d' + x, i)],
      ['求零点', 'plot', () => add('\\operatorname{solve}\\left(' + expr + ',' + x + '\\right)', i)],
    );
  }
  if (r.latex.includes('=') || r.latex.includes('\\coloneq')) {
    opts.push(null);
    for (const [id, label] of [
      ['auto', '自动识别'],
      ['define', '作为定义'],
      ['equation', '作为方程'],
    ]) {
      opts.push([label, r.mode === id ? 'check' : null, () => mode(id)]);
    }
  }
  if (
    v.kind === 'variable' &&
    /^-?\d+(\.\d+)?$/.test(
      r.latex
        .split(/=|\\coloneqq?/)
        .pop()
        .trim(),
    )
  ) {
    opts.push([
      r.slider ? '隐藏滑块' : '显示滑块',
      'vars',
      () => {
        r.slider = !r.slider;
        showResult(v, i);
        persist();
      },
    ]);
  }
  opts.push(
    null,
    ['在下方插入', 'plus', () => add('', i)],
    ['删除此行', 'trash', () => remove(i), 'danger'],
  );
  popup(anchor, opts);
}
function source() {
  if (classic.visible) return classic.source();
  const r = current(),
    i = doc.active;
  editLatex(r.latex, (value) => {
    r.latex = value;
    fields[i].mf.setValue(value, { silenceNotifications: true });
    schedule(0);
  });
}
function editLatex(initial, apply, label = '应用') {
  const area = make('textarea');
  area.spellcheck = false;
  area.value = initial;
  area.oninput = () => area.setCustomValidity('');
  area.placeholder = '\\frac{x^2-1}{x-1}';
  area.maxLength = 1024;
  modal(
    '编辑 LaTeX',
    area,
    () => {
      if (
        /\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)/i.test(area.value)
      ) {
        area.setCustomValidity('不支持此命令');
        area.reportValidity();
        return false;
      }
      const raw = area.value.trim().replace(/^\$+|\$+$/g, '');
      // Normalize copied Sum[Power[x,-n],{n,1,+∞}] to an editable math field.
      const formula = raw.replace(
        /^Sum\[\s*Power\[\s*([A-Za-z])\s*,\s*(-?[A-Za-z])\s*\]\s*,\s*\{\s*([A-Za-z])\s*,\s*(-?\d+)\s*,\s*\+?(?:∞|Infinity)\s*\}\s*\]$/,
        '\\sum_{$3=$4}^{+\\infty}$1^{$2}',
      );
      apply(formula);
    },
    label,
  );
  area.focus();
  area.select();
}
function renderAnalysis(message = '') {
  const summary = $('#quick'),
    pane = $('#analysis');
  pane.replaceChildren();
  summary.replaceChildren();
  const r = output();
  if (r.exact) {
    const label = make('div', 'featured');
    label.append(make('small', '', '当前表达式'), math(current().latex));
    pane.append(label);
    if (r.guards) pane.append(card(r.convergence ? '收敛条件' : '成立条件', r.guards));
  }
  if (r.infiniteSum) {
    summary.append(card('无穷和', r.exact));
    pane.append(card('无穷和', r.exact));
    if (r.guards) summary.append(card(r.convergence ? '收敛条件' : '成立条件', r.guards));
    else if (r.approx) summary.append(card('数值近似', r.approx));
    for (const c of cards) pane.append(card(c.title, c.latex, true, c.text));
  } else if (r.axis) {
    const names = ['零点', '驻点横坐标', '一阶导数', '二阶导数', '实数连续区间'];
    const picks = names
      .map((t) => cards.find((c) => c.title === t))
      .filter(Boolean)
      .slice(0, 2);
    if (picks.length) summary.append(...picks.map((c) => card(c.title, c.latex)));
    for (const c of cards) pane.append(card(c.title, c.latex, true, c.text));
  } else if (r.exact) {
    const title = r.numeric ? '数值近似' : '精确结果';
    summary.append(card(title, r.exact));
    pane.append(card(title, r.exact));
    for (const c of cards) pane.append(card(c.title, c.latex, true, c.text));
    if (r.approx) {
      summary.append(card('数值近似', r.approx));
      pane.append(card('数值近似', r.approx));
    }
  }
  if (!summary.children.length) {
    const msg = message || r.error || r.text || (r.axis ? '正在分析…' : '选择表达式查看结果');
    pane.append(make('p', 'hint', msg));
    summary.append(make('p', 'hint', msg));
  }
  $('#preview h3').textContent = r.axis ? '函数分析' : '计算结果';
}
function card(name, latex, insert = false, text) {
  const box = make('div', 'card');
  box.append(make('small', '', name));
  if (latex) box.append(math(latex));
  if (text) box.append(make('span', 'analysis-note', text));
  if (insert && latex) {
    const b = btn('', () => copy(latex), 'copy', 'icon');
    b.title = '复制 LaTeX';
    box.append(b);
  }
  return box;
}
function vars() {
  const pane = $('#vars');
  pane.replaceChildren();
  const found = new Map();
  results.forEach((r, i) => {
    if (r.label) found.set(r.name, i);
  });
  if (!found.size) pane.append(make('p', 'hint', '输入 a=2 或 f(x)=x² 来定义变量和函数。'));
  for (const i of found.values()) {
    const r = results[i],
      b = btn('', () => focusRow(i), null, 'var');
    b.append(math(r.label + '=' + r.exact), make('small', '', '第 ' + (i + 1) + ' 行'), icon('right'));
    pane.append(b);
  }
}
function tab(id) {
  activeTab = id;
  $$('[data-tab]').forEach((el) => el.classList.toggle('active', el.dataset.tab === id));
  for (const key of ['graph', 'analysis', 'vars']) $('#' + key).hidden = key !== id;
  if (id === 'graph') plot.resize();
}
function replaceDoc(d) {
  if (doc.items.some((r) => r.latex.trim() || r.snapshot)) {
    modal(
      '切换工作区',
      make('p', '', '当前内容将被替换。需要保留的话，请先将当前工作区另存为文件。'),
      () => setDoc(d),
      '继续',
    );
  } else setDoc(d);
}
function rename() {
  const field = make('input', 'text');
  field.value = doc.name;
  field.maxLength = 64;
  modal('重命名工作区', field, () => {
    doc.name = field.value.trim() || '未命名工作区';
    title();
    persist();
  });
  field.focus();
  field.select();
}
async function save() {
  try {
    if (await api.save(doc)) toast('工作区已保存到文件');
  } catch {
    toast('保存失败，请检查文件权限或公式长度');
  }
}
async function load() {
  try {
    const d = await api.load();
    if (d) replaceDoc(d);
  } catch {
    toast('文件无效或版本不兼容');
  }
}
function prefs() {
  const target = classic.visible ? classic.settings : doc;
  const box = make('div', 'settings');
  const domain = make('select'),
    digits = make('input');
  domain.append(new Option('实数 ℝ', 'real'), new Option('复数 ℂ', 'complex'));
  domain.value = target.domain;
  digits.type = 'number';
  digits.value = target.digits;
  digits.min = 3;
  digits.max = 100;
  digits.required = true;
  for (const [label, control] of [
    ['默认变量和方程数域', domain],
    ['近似值有效数字', digits],
  ]) {
    const line = make('label', '', label);
    line.append(control);
    box.append(line);
  }
  box.append(
    make(
      'p',
      'hint',
      classic.visible
        ? '查询使用弧度。此处的设置只影响经典查询。'
        : '使用弧度。切换数域会重新计算所有表达式，图像仅展示实值部分。',
    ),
  );
  modal(
    '数学环境',
    box,
    () => {
      if (!digits.reportValidity()) return false;
      if (classic.visible) return classic.updateOptions(domain.value, Number(digits.value));
      doc.domain = domain.value;
      doc.digits = Number(digits.value);
      title();
      schedule(0);
    },
    '应用',
  );
}
function help() {
  const box = make('div', 'help');
  box.append(
    make(
      'p',
      '',
      classic.visible
        ? '按 Enter 提交单次查询。空格或右箭头离开当前层，Tab 跳至下一个空位。分母与指数内的加减请用括号。Esc 取消计算。经典查询不会读取工作台中的变量。可用 ⌘/Ctrl + 1 或 2 切换视图。'
        : '按 Enter 进入下一行，Shift + Enter 插入一行。点彩色圆点切换曲线，点行末菜单可添加滑块、切换等号含义或冻结结果副本。',
    ),
  );
  if (classic.visible)
    box.append(
      make(
        'p',
        'hint',
        '切到「文本」可输入 sum x^n/n from n=1 to infinity、求导 x^3、solve x^2 <= 4、6 choose 2、gcd(18,24)。mean、median、variance 和 stdev 接受逗号分隔的数字，方差和标准差按总体计算。',
      ),
    );
  box.append(make('h3', '', classic.visible ? '点击示例直接计算' : '点击示例，插入当前行下方'));
  const examples = [
    ['高阶导数', '\\frac{d^2}{dx^2}\\sin(x)'],
    ['定积分', '\\int_0^1 x^2\\,dx'],
    ['极限', '\\lim_{x\\to 0}\\frac{\\sin(x)}{x}'],
    ['函数级数', '\\sum_{n=1}^{+\\infty}x^{-n}'],
    ['级数', '\\sum_{n=1}^{\\infty}\\frac{1}{n^2}'],
    ['方程', 'x^2-5x+6=0'],
    ['幂级数与端点', '\\sum_{n=1}^{\\infty}\\frac{x^n}{n}'],
    ['不等式', 'x^2\\le 4'],
    ['行列式', '\\operatorname{det}([1,2;3,4])'],
    ['展开', '\\operatorname{expand}((x+1)^3)'],
    ['因式分解', '\\operatorname{factor}(x^2-1)'],
    ['数值近似', '\\frac{\\pi}{7}'],
    ['方程组', '\\begin{cases}x+y=3\\\\x-y=1\\end{cases}'],
    ['微分方程', "\\begin{cases}y''(x)+y(x)=0\\\\y(0)=1\\\\y'(0)=0\\end{cases}"],
    ['连写不等式', '-1<2x+1\\le 5'],
    ['混合偏导数', '\\operatorname{partial}(x^2y,x,y)'],
    ['梯度', '\\operatorname{grad}(x^2+y^2,x,y)'],
    ['特征值', '\\operatorname{eigenvalues}([2,1;1,2])'],
    ['数值求根', '\\operatorname{nsolve}(\\cos(x)-x,x,1)'],
    ['数值积分', '\\operatorname{nint}(\\sin(\\cos(x)),x,0,1)'],
    ['区间最大值', '\\operatorname{maximize}(x(1-x),x,0,1)'],
    ['拉普拉斯变换', '\\operatorname{laplace}(\\sin(t),t,s)'],
    ['二项分布', '\\operatorname{binomcdf}(10,0.5,3)'],
    ['泰勒展开', '\\operatorname{series}(\\sin(x),x,0,6)'],
  ];
  const grid = make('div', 'examples');
  for (const [name, text] of examples) {
    const b = btn('', () => {
      $('#dialog').close();
      if (classic.visible) classic.use({ latex: text });
      else add(text, doc.active);
    });
    b.append(make('small', '', name), math(text));
    grid.append(b);
  }
  box.append(
    grid,
    make(
      'p',
      'hint',
      '逐行引用上文，变量名为单字母。e、i、π 为常量，ln 和 log 默认为自然对数。建议明确使用括号。支持常用 LaTeX 数学子集。',
    ),
    make('p', 'hint', '弦算 XianCalc · 0.4.0　离线计算 · SymPy / MathLive'),
  );
  modal('使用帮助', box);
}
function toggle() {
  document.body.classList.toggle(matchMedia('(max-width: 760px)').matches ? 'overlay' : 'collapsed');
  if (!document.body.classList.contains('collapsed')) plot.resize();
}
function controls() {
  $('#file').onclick = () =>
    popup($('#file'), [
      ['新建工作区', 'plus', () => replaceDoc(blank())],
      ['打开文件…', 'open', load],
      ['另存为…', 'save', save],
      ['重命名', 'edit', rename],
      null,
      ['示例 · 函数探索', 'plot', () => replaceDoc(demo())],
      ['示例 · 可去间断点', 'plot', () => replaceDoc(demo(true))],
    ]);
  $('#help').onclick = help;
  $('#prefs').onclick = prefs;
  $('#hide').onclick = $('#toggle').onclick = toggle;
  $('#newRow').onclick = $('#append').onclick = () => add();
  $('#source').onclick = source;
  $('#seeAll').onclick = () => tab('analysis');
  $$('[data-tab]').forEach((b) => (b.onclick = () => tab(b.dataset.tab)));
  const divider = $('#divider');
  divider.onpointerdown = (e) => divider.setPointerCapture(e.pointerId);
  divider.onpointermove = (e) => {
    if (!divider.hasPointerCapture(e.pointerId)) return;
    const x = Math.min(innerWidth - 350, Math.max(360, e.clientX));
    $('main').style.setProperty('--split', (100 * x) / innerWidth + '%');
  };
  const tools = [
    ['\\frac{\\square}{\\square}', '\\frac{#@}{#?}', '分数'],
    ['x^2', '#@^{2}', '平方'],
    ['\\sqrt{\\square}', '\\sqrt{#@}', '根号'],
    ['x^{\\square}', '#@^{#?}', '幂'],
    ['\\pi', '\\pi', '圆周率'],
    ['\\sin', '\\sin(#@)', '正弦'],
    ['\\frac{d}{dx}', '\\frac{d}{dx}(#@)', '求导'],
    ['\\int', '\\int_{#?}^{#?}#@\\,dx', '定积分'],
    ['\\sum', '\\sum_{n=1}^{#?}#@', '求和'],
    ['\\lim', '\\lim_{x\\to #?}#@', '极限'],
    ['\\infty', '\\infty', '无穷'],
  ];
  for (const [label, tpl, title] of tools) {
    const b = btn('', () => {
      const mf = classic.visible ? classic.mf : fields[doc.active].mf;
      mf.focus();
      const template =
        mf.selectionIsCollapsed && !['分数', '平方', '幂'].includes(title)
          ? tpl.replace('#@', '#?')
          : tpl;
      mf.insert(template, { selectionMode: 'placeholder' });
    });
    b.onpointerdown = (e) => e.preventDefault();
    b.append(math(label));
    b.title = title;
    b.setAttribute('aria-label', title);
    $('#tools').append(b);
  }
  $('#keyboard').onpointerdown = (e) => e.preventDefault();
  $('#keyboard').onclick = () => {
    (classic.visible ? classic.mf : fields[doc.active].mf).focus();
    window.mathVirtualKeyboard.visible = !window.mathVirtualKeyboard.visible;
  };
  new ResizeObserver(() => {
    if (!classic?.visible && doc && fields[doc.active])
      fields[doc.active].row.scrollIntoView({ block: 'nearest' });
  }).observe($('#scroller'));
  document.addEventListener(
    'keydown',
    (e) => {
      if (e.key === 'Escape') $('#popover').hidden = true;
      if ($('#dialog').open || !(e.metaKey || e.ctrlKey)) return;
      if (!classic) return;
      const shortcuts = {
        1: () => classic.switch('classic'),
        2: () => classic.switch('workbench'),
        l: source,
        ...(classic.visible
          ? {
              n: () => classic.fill(''),
              k: () => {
                const target = classic.plain.enabled ? classic.plain.field : classic.mf;
                target.focus();
                target.select();
              },
            }
          : { s: save, o: load, n: () => replaceDoc(blank()) }),
      };
      const fn = shortcuts[e.key.toLowerCase()];
      if (fn) {
        e.preventDefault();
        fn();
      }
    },
    true,
  );
}
let started = false;
async function init() {
  if (started) return;
  started = true;
  api = window.pywebview.api;
  MathfieldElement.fontsDirectory = './vendor/fonts';
  MathfieldElement.soundsDirectory = null;
  MathfieldElement.locale = 'zh-CN';
  plot = new Plot(updateGraph);
  controls();
  const [previous, preferences] = await Promise.all([api.restore(), api.preferences()]);
  if (previous.error || preferences.error) toast(previous.error || preferences.error);
  doc = previous.doc || (previous.error ? blank() : demo());
  classic = new ClassicQuery(preferences);
  classic.switch(classic.settings.view, true);
}
if (window.pywebview?.api) init();
else window.addEventListener('pywebviewready', init, { once: true });

window.xianTestState = () => ({
  mathResult: classic && !classic.busy && !$('#queryResults').hidden ? classic.row : null,
  geometric:
    !!$('.query-conditions')?.innerText.includes('收敛条件') &&
    $('#queryResults').innerText.includes('部分和'),
  powerSeries:
    !!$('#interpretation .math') &&
    $('#queryResults').innerText.includes('条件收敛') &&
    $('#queryResults').innerText.includes('一致收敛'),
  classicReady: !!classic && classic.visible && $$('.sample').length === 6,
  report: !!classic && !classic.busy && !$('#queryResults').hidden && $$('.result-pod').length >= 5,
  ready: !dirty && !!doc && cards.length >= 2 && plot.curves.length > 0 && saved,
  saved,
  curves: plot?.curves.length,
  cards: cards.length,
  result: results.at(-1)?.exact || '',
  fonts: document.fonts.check('16px KaTeX_Main'),
  error: window.xianError || '',
});
