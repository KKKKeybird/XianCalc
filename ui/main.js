'use strict';
window.addEventListener('error', (e) => (window.xianError = e.message));
window.addEventListener('unhandledrejection', (e) => (window.xianError = String(e.reason)));
const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const make = (tag, cls = '', text = '') => {
  const el = document.createElement(tag);
  el.className = cls;
  setText(el, text);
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
  setText($('#toast'), text);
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
function modal(title, body, confirm, yes = tr('ok')) {
  const d = $('#dialog'),
    box = $('#inside');
  const head = make('div', 'modal-head');
  head.append(
    make('h2', '', title),
    btn('', () => d.close(), 'close', 'icon'),
  );
  tooltip(head.querySelector('button'), tr('close'));
  box.replaceChildren(head, body);
  if (confirm) {
    const controls = make('div', 'controls');
    controls.append(
      btn(tr('cancel'), () => d.close()),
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
  return {
    name: t('untitled'),
    template: 'untitled',
    version: 1,
    digits: 12,
    domain: 'real',
    active: 0,
    items: [item()],
  };
}
function demo(hole = false) {
  const d = blank();
  d.template = hole ? 'discontinuity' : 'exploration';
  d.name = t(d.template);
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
function workspaceName() {
  return ['untitled', 'exploration', 'discontinuity'].includes(doc.template)
    ? t(doc.template)
    : doc.name;
}
function title() {
  setText($('#title'), workspaceName);
  const target = classic.visible ? classic.settings : doc;
  setText($('#domain'), tr(target.domain));
  setText($('#digits'), tr('digits', target.digits));
}
function showSaved() {
  setText($('#saveState'), tr('saved'));
  $('#saveState').prepend(icon('check'));
}
function persist() {
  saved = false;
  revision++;
  clearTimeout(saving);
  setText($('#saveState'), tr('saving'));
  const rev = revision;
  saving = setTimeout(async () => {
    try {
      await api.autosave(doc, rev);
      if (rev === revision) {
        saved = true;
        showSaved();
      }
    } catch {
      setText($('#saveState'), tr('unsaved'));
    }
  }, 150);
}
function setDoc(d, saveDoc = true) {
  doc = d;
  doc.active = Math.max(
    0,
    Math.min(doc.items.length - 1, Number.isInteger(d.active) ? d.active : 0),
  );
  results = [];
  cards = [];
  plot.curves = [];
  plot.view =
    d.template === 'discontinuity' ? { x: 0, y: 1.5, span: 14 } : { x: 0, y: 0, span: 11 };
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
  else if (saved) showSaved();
  $('#sheet').classList.add('pending');
  debounce = setTimeout(calculate, wait);
}
function status(message = '', cancel = true) {
  $('#status').hidden = !message;
  setText($('#status span'), message);
  setText($('#stop'), tr(cancel ? 'cancel' : 'retry'));
  $('#stop').onclick = () => {
    if (!cancel) {
      schedule(0);
      return;
    }
    api.cancel(seq);
    generation++;
    running = false;
    dirty = true;
    status(tr('cancelled'), false);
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
    .catch(() => ({ error: tr('connectionFailed') }));
}
async function calculate() {
  const id = generation;
  running = true;
  const spin = setTimeout(() => {
    if (id === generation) status(tr('calculating'));
  }, 450);
  const reply = await request('calc');
  clearTimeout(spin);
  if (id !== generation) return;
  running = false;
  if (!reply.rows) {
    status(resultText(reply, 'error') || tr('cancelled'), false);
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
  renderAnalysis(resultText(reply, 'error') || (!cards.length ? tr('noAnalysis') : ''));
}
function plotted() {
  const indices = results
    .map((r, i) => (r.axis && doc.items[i]?.pinned ? i : -1))
    .filter((i) => i >= 0);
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
    setText(hint, tr('plotHint'));
    plot.curves = [];
    plot.draw();
    return;
  }
  const reply = await request('plot', { indices, ...plot.range });
  if (id !== graphId) return;
  plot.curves = (reply.curves || []).map((c) => ({ ...c, color: color(c.index) }));
  if (!plot.curves.length) {
    hint.hidden = false;
    setText(hint, resultText(reply, 'error') || tr('noPlot'));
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
  if (doc.items.length >= 80) return toast(tr('rowLimit'));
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
          return toast(tr('curveLimit'));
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
    attr(mf, 'aria-label', tr('expression', i + 1));
    attr(mf, 'placeholder', () => '\\text{' + t('placeholder') + '}');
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
    attr(more, 'title', tr('rowMenu'));
    attr(more, 'aria-label', tr('rowActions', i + 1));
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
    tooltip(dot, tr(shown.includes(i) ? 'hideCurve' : 'showCurve'));
  });
}
function showResult(r, i) {
  const { answer, slider, mf } = fields[i],
    d = doc.items[i];
  answer.replaceChildren();
  if (r.error)
    answer.append(
      d.latex.includes('\\placeholder')
        ? make('span', 'note', tr('fillSlots'))
        : make('span', 'error', resultText(r, 'error')),
    );
  else if (r.text) answer.append(make('span', 'note', resultText(r, 'text')));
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
      attr(b, 'title', tr('copyResultLatex'));
      b.append(math((r.kind === 'equation' ? '' : '=\\;') + r.exact));
      answer.append(b);
    }
    if (r.approx) answer.append(math('\\approx\\;' + r.approx));
    if (r.guards) answer.append(math(r.guards));
    if (r.note) answer.append(make('span', 'note', resultText(r, 'note')));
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
    attr(badge, 'title', tr('removeSnapshot'));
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
    toast(tr('copied'));
  } catch {
    toast(tr('copyFailed'));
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
    [tr('editLatex'), 'code', source],
    [tr('copyFormula'), 'copy', () => copy(r.latex)],
  ];
  if (v.exact && !dirty) {
    opts.push([tr('copyResult'), 'copy', () => copy(v.exact)]);
    opts.push([
      r.snapshot ? tr('removeSnapshot') : tr('snapshot'),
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
      [
        tr('differentiate'),
        'analytic',
        () => add('\\frac{d}{d' + x + '}\\left(' + expr + '\\right)', i),
      ],
      [tr('indefiniteIntegral'), 'calc', () => add('\\int \\left(' + expr + '\\right)\\,d' + x, i)],
      [
        tr('findZeros'),
        'plot',
        () => add('\\operatorname{solve}\\left(' + expr + ',' + x + '\\right)', i),
      ],
    );
  }
  if (r.latex.includes('=') || r.latex.includes('\\coloneq')) {
    opts.push(null);
    for (const [id, label] of [
      ['auto', tr('auto')],
      ['define', tr('define')],
      ['equation', tr('asEquation')],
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
      r.slider ? tr('hideSlider') : tr('showSlider'),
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
    [tr('insertBelow'), 'plus', () => add('', i)],
    [tr('deleteRow'), 'trash', () => remove(i), 'danger'],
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
function editLatex(initial, apply, label = tr('apply')) {
  const area = make('textarea');
  area.spellcheck = false;
  area.value = initial;
  area.oninput = () => area.setCustomValidity('');
  area.placeholder = '\\frac{x^2-1}{x-1}';
  area.maxLength = 1024;
  modal(
    tr('editLatex'),
    area,
    () => {
      if (
        /\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)/i.test(
          area.value,
        )
      ) {
        area.setCustomValidity(t('unsupported'));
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
    label.append(make('small', '', tr('currentExpression')), math(current().latex));
    pane.append(label);
    if (r.guards)
      pane.append(card(r.convergence ? tr('convergenceConditions') : tr('conditions'), r.guards));
  }
  if (r.infiniteSum) {
    summary.append(card(tr('infiniteSum'), r.exact));
    pane.append(card(tr('infiniteSum'), r.exact));
    if (r.guards)
      summary.append(
        card(r.convergence ? tr('convergenceConditions') : tr('conditions'), r.guards),
      );
    else if (r.approx) summary.append(card(tr('approximation'), r.approx));
    for (const c of cards)
      pane.append(card(resultText(c, 'title'), c.latex, true, resultText(c, 'text')));
  } else if (r.axis) {
    const ids = ['zeros', 'stationary', 'firstDerivative', 'secondDerivative', 'continuity'];
    const picks = ids
      .map((id) => cards.find((c) => c.titleId === id))
      .filter(Boolean)
      .slice(0, 2);
    if (picks.length) summary.append(...picks.map((c) => card(resultText(c, 'title'), c.latex)));
    for (const c of cards)
      pane.append(card(resultText(c, 'title'), c.latex, true, resultText(c, 'text')));
  } else if (r.exact) {
    const title = r.numeric ? tr('approximation') : tr('exact');
    summary.append(card(title, r.exact));
    pane.append(card(title, r.exact));
    for (const c of cards)
      pane.append(card(resultText(c, 'title'), c.latex, true, resultText(c, 'text')));
    if (r.approx) {
      summary.append(card(tr('approximation'), r.approx));
      pane.append(card(tr('approximation'), r.approx));
    }
  }
  if (!summary.children.length) {
    const msg =
      message ||
      resultText(r, 'error') ||
      resultText(r, 'text') ||
      (r.axis ? tr('analyzing') : tr('selectExpression'));
    pane.append(make('p', 'hint', msg));
    summary.append(make('p', 'hint', msg));
  }
  setText($('#preview h3'), tr(r.axis ? 'functionAnalysis' : 'calculationResult'));
}
function card(name, latex, insert = false, text) {
  const box = make('div', 'card');
  box.append(make('small', '', name));
  if (latex) box.append(math(latex));
  if (text) box.append(make('span', 'analysis-note', text));
  if (insert && latex) {
    const b = btn('', () => copy(latex), 'copy', 'icon');
    tooltip(b, tr('copyLatex'));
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
  if (!found.size) pane.append(make('p', 'hint', tr('defineHint')));
  for (const i of found.values()) {
    const r = results[i],
      b = btn('', () => focusRow(i), null, 'var');
    b.append(math(r.label + '=' + r.exact), make('small', '', tr('row', i + 1)), icon('right'));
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
      tr('switchWorkspace'),
      make('p', '', tr('replaceWarning')),
      () => setDoc(d),
      tr('continue'),
    );
  } else setDoc(d);
}
function rename() {
  const field = make('input', 'text');
  field.value = workspaceName();
  field.maxLength = 64;
  modal(tr('renameWorkspace'), field, () => {
    delete doc.template;
    doc.name = field.value.trim() || t('untitled');
    title();
    persist();
  });
  field.focus();
  field.select();
}
async function save() {
  try {
    const file = { ...doc, name: workspaceName() };
    if (await api.save(file, language)) toast(tr('fileSaved'));
  } catch {
    toast(tr('saveFailed'));
  }
}
async function load() {
  try {
    const d = await api.load(language);
    if (d) replaceDoc(d);
  } catch {
    toast(tr('invalidFile'));
  }
}
function prefs() {
  const target = classic.visible ? classic.settings : doc;
  const box = make('div', 'settings');
  const domain = make('select'),
    digits = make('input');
  domain.append(new Option(t('realOption'), 'real'), new Option(t('complexOption'), 'complex'));
  domain.value = target.domain;
  digits.type = 'number';
  digits.value = target.digits;
  digits.min = 3;
  digits.max = 100;
  digits.required = true;
  for (const [label, control] of [
    [tr('domainSetting'), domain],
    [tr('digitsSetting'), digits],
  ]) {
    const line = make('label', '', label);
    line.append(control);
    box.append(line);
  }
  box.append(make('p', 'hint', classic.visible ? tr('classicSettings') : tr('workspaceSettings')));
  modal(
    tr('settings'),
    box,
    () => {
      if (!digits.reportValidity()) return false;
      if (classic.visible) return classic.updateOptions(domain.value, Number(digits.value));
      doc.domain = domain.value;
      doc.digits = Number(digits.value);
      title();
      schedule(0);
    },
    tr('apply'),
  );
}
function help() {
  const box = make('div', 'help');
  box.append(make('p', '', classic.visible ? tr('classicHelp') : tr('workspaceHelp')));
  if (classic.visible) box.append(make('p', 'hint', tr('textHelp')));
  box.append(make('h3', '', classic.visible ? tr('calculateExample') : tr('insertExample')));
  const examples = [
    [tr('higherDerivative'), '\\frac{d^2}{dx^2}\\sin(x)'],
    [tr('definiteIntegral'), '\\int_0^1 x^2\\,dx'],
    [tr('limit'), '\\lim_{x\\to 0}\\frac{\\sin(x)}{x}'],
    [tr('functionSeries'), '\\sum_{n=1}^{+\\infty}x^{-n}'],
    [tr('series'), '\\sum_{n=1}^{\\infty}\\frac{1}{n^2}'],
    [tr('equation'), 'x^2-5x+6=0'],
    [tr('endpoints'), '\\sum_{n=1}^{\\infty}\\frac{x^n}{n}'],
    [tr('inequality'), 'x^2\\le 4'],
    [tr('determinant'), '\\operatorname{det}([1,2;3,4])'],
    [tr('expand'), '\\operatorname{expand}((x+1)^3)'],
    [tr('factor'), '\\operatorname{factor}(x^2-1)'],
    [tr('approximation'), '\\frac{\\pi}{7}'],
    [tr('system'), '\\begin{cases}x+y=3\\\\x-y=1\\end{cases}'],
    [tr('ode'), "\\begin{cases}y''(x)+y(x)=0\\\\y(0)=1\\\\y'(0)=0\\end{cases}"],
    [tr('chain'), '-1<2x+1\\le 5'],
    [tr('mixed'), '\\operatorname{partial}(x^2y,x,y)'],
    [tr('gradient'), '\\operatorname{grad}(x^2+y^2,x,y)'],
    [tr('eigenvalues'), '\\operatorname{eigenvalues}([2,1;1,2])'],
    [tr('findRoot'), '\\operatorname{nsolve}(\\cos(x)-x,x,1)'],
    [tr('numericIntegral'), '\\operatorname{nint}(\\sin(\\cos(x)),x,0,1)'],
    [tr('intervalMax'), '\\operatorname{maximize}(x(1-x),x,0,1)'],
    [tr('laplace'), '\\operatorname{laplace}(\\sin(t),t,s)'],
    [tr('binomial'), '\\operatorname{binomcdf}(10,0.5,3)'],
    [tr('taylor'), '\\operatorname{series}(\\sin(x),x,0,6)'],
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
  box.append(grid, make('p', 'hint', tr('mathHelp')), make('p', 'hint', tr('about')));
  modal(tr('helpTitle'), box);
}
function toggle() {
  document.body.classList.toggle(
    matchMedia('(max-width: 760px)').matches ? 'overlay' : 'collapsed',
  );
  if (!document.body.classList.contains('collapsed')) plot.resize();
}
function controls() {
  $('#file').onclick = () =>
    popup($('#file'), [
      [tr('newWorkspace'), 'plus', () => replaceDoc(blank())],
      [tr('open'), 'open', load],
      [tr('saveAs'), 'save', save],
      [tr('rename'), 'edit', rename],
      null,
      [tr('demoFunction'), 'plot', () => replaceDoc(demo())],
      [tr('demoHole'), 'plot', () => replaceDoc(demo(true))],
    ]);
  // Preserve the active math field, selection and text draft during a switch.
  $('#language').onpointerdown = (e) => e.preventDefault();
  $('#language').onclick = () => {
    setLanguage(language === 'en' ? 'zh-CN' : 'en');
    classic.settings.language = language;
    classic.remember();
  };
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
    ['\\frac{\\square}{\\square}', '\\frac{#@}{#?}', 'fraction'],
    ['x^2', '#@^{2}', 'square'],
    ['\\sqrt{\\square}', '\\sqrt{#@}', 'squareRoot'],
    ['x^{\\square}', '#@^{#?}', 'power'],
    ['\\pi', '\\pi', 'pi'],
    ['\\sin', '\\sin(#@)', 'sine'],
    ['\\frac{d}{dx}', '\\frac{d}{dx}(#@)', 'differentiate'],
    ['\\int', '\\int_{#?}^{#?}#@\\,dx', 'definiteIntegral'],
    ['\\sum', '\\sum_{n=1}^{#?}#@', 'sum'],
    ['\\lim', '\\lim_{x\\to #?}#@', 'limit'],
    ['\\infty', '\\infty', 'infinity'],
  ];
  for (const [label, tpl, toolId] of tools) {
    const b = btn('', () => {
      const mf = classic.visible ? classic.mf : fields[doc.active].mf;
      mf.focus();
      const template =
        mf.selectionIsCollapsed && !['fraction', 'square', 'power'].includes(toolId)
          ? tpl.replace('#@', '#?')
          : tpl;
      mf.insert(template, { selectionMode: 'placeholder' });
    });
    b.onpointerdown = (e) => e.preventDefault();
    b.append(math(label));
    b.dataset.tool = toolId;
    tooltip(b, tr(toolId));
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
  const [previous, preferences] = await Promise.all([api.restore(), api.preferences()]);
  initLanguage(preferences.language);
  plot = new Plot(updateGraph);
  controls();
  if (previous.error || preferences.error)
    toast(resultText(previous, 'error') || resultText(preferences, 'error'));
  doc = previous.doc || (previous.error ? blank() : demo());
  classic = new ClassicQuery({ ...preferences, language });
  classic.switch(classic.settings.view, true);
}
if (window.pywebview?.api) init();
else window.addEventListener('pywebviewready', init, { once: true });

window.xianTestState = () => ({
  mathResult: classic && !classic.busy && !$('#queryResults').hidden ? classic.row : null,
  geometric: !!classic?.row?.convergence && !!$('[data-card="partialSum"]'),
  powerSeries:
    !!$('#interpretation .math') &&
    !!$('[data-card="conditional"]') &&
    !!$('[data-card="uniform"]'),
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
