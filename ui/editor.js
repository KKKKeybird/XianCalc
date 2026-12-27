'use strict';

// Inspect MathLive's public offset information. Never rewrite the whole field
// when moving between structures, so selection and undo remain native.
function fieldContext(mf) {
  const p = mf.position;
  const item = mf.getElementInfo(p);
  const depth = item?.depth || 0;
  if (!depth) return {};
  for (let k = p + 1; k <= mf.lastOffset; k++) {
    const outer = mf.getElementInfo(k);
    if (!outer || outer.depth >= depth) continue;
    const latex = outer.latex || '';
    let part = '';
    if (/^\\(?:d|t)?frac/.test(latex)) {
      let numerator = false;
      for (let i = p + 1; i < k; i++) {
        const e = mf.getElementInfo(i);
        if (e?.depth === depth && e.latex === '') {
          numerator = true;
          break;
        }
      }
      part = numerator ? '分子' : '分母';
    } else if (/^\\sqrt/.test(latex)) part = '根号内';
    else if (/^(?:\^|\\(?:sin|cos|tan|ln|log)\^)/.test(latex)) part = '指数';
    else if (/^\\(?:sum|prod|int|lim)/.test(latex)) part = '上下限';
    else if (/^\\left/.test(latex)) part = '括号内';
    let before = p;
    while (before > 0 && mf.getElementInfo(before)?.depth >= depth) before--;
    return { part, before, end: k === p + 1, prev: item.latex, after: k };
  }
  return {};
}

function nextSlot(mf, reverse = false) {
  const start = mf.position;
  for (let j = 1; j <= mf.lastOffset; j++) {
    const k = (start + (reverse ? -j : j) + mf.lastOffset + 1) % (mf.lastOffset + 1);
    if (mf.getElementInfo(k)?.latex?.startsWith('\\placeholder')) {
      mf.selection = [k - 1, k];
      return true;
    }
  }
  return false;
}

function hintFor(mf) {
  if (!mf.isConnected || document.activeElement !== mf) return;
  const hint = mf.id === 'queryField' ? $('#queryHint') : $('#sheetHint');
  const { part } = fieldContext(mf);
  const count = (mf.value.match(/\\placeholder/g) || []).length;
  let msg = part ? part + '  ·  空格退出当前层' : '';
  if (part === '指数' || part === '分母' || part === '根号内') msg += '  ·  加减式请用括号';
  if (count)
    msg = (part ? part + '  ·  ' : '') + '还有 ' + count + ' 个空位  ·  Tab 下一项，Shift + Tab 上一项';
  hint.textContent =
    msg ||
    (mf.id === 'queryField'
      ? 'Enter 计算　 / 输入分数　 ^ 输入指数　 Tab 跳至下一空位'
      : 'Enter 下一行　 Shift + Enter 插入行　 Tab 切换空位');
}

function attachEditor(mf) {
  mf.smartSuperscript = false;
  mf.removeExtraneousParentheses = false;
  const hint = () => requestAnimationFrame(() => hintFor(mf));
  for (const event of ['input', 'selection-change', 'focus', 'keyup', 'pointerup'])
    mf.addEventListener(event, hint);
  mf.addEventListener(
    'keydown',
    (e) => {
      if (
        !e.isComposing &&
        (e.ctrlKey || e.metaKey) &&
        !e.altKey &&
        (e.key.toLowerCase() === 'z' || (e.ctrlKey && e.key.toLowerCase() === 'y'))
      ) {
        e.stopImmediatePropagation();
        e.preventDefault();
        mf.executeCommand(e.shiftKey || e.key.toLowerCase() === 'y' ? 'redo' : 'undo');
        mf.dispatchEvent(new Event('input'));
        hint();
        return;
      }
      if (e.isComposing || e.ctrlKey || e.metaKey || e.altKey || mf.mode === 'latex') return;
      const take = () => {
        e.preventDefault();
        e.stopImmediatePropagation();
      };
      if ((e.key === 'Tab' || e.key === 'Enter') && mf.value.includes('\\placeholder')) {
        if (nextSlot(mf, e.shiftKey)) {
          take();
          hint();
          return;
        }
      }
      if (!mf.selectionIsCollapsed) return;
      const at = fieldContext(mf);
      if (e.key === ' ' && at.after) {
        take();
        mf.position = at.after;
        hint();
        return;
      }
      if (e.key === 'Backspace' && at.end && at.prev === '' && at.part === '指数') {
        take();
        mf.selection = [at.before, at.after];
        mf.executeCommand('deleteBackward');
        mf.dispatchEvent(new Event('input'));
        return;
      }
      // At the end of an ungrouped denominator, power or radical, continue
      // on the baseline. Parentheses explicitly keep operators inside.
      if (
        !['+', '-', '=', '<', '>', '/', '*', ',', ')', ']'].includes(e.key) &&
        !/^[a-zA-Z(]$/.test(e.key)
      )
        return;
      for (let i = 0; i < 16; i++) {
        const { part, end, prev, after, before } = fieldContext(mf);
        if (!end || !prev || /^(?:[+\-=]|\\(?:cdot|times))$/.test(prev)) break;
        if (!['指数', '分母', '根号内'].includes(part)) break;
        if (/^[a-zA-Z(]$/.test(e.key) && !(part === '指数' && /^[0-9]$/.test(prev))) break;
        mf.position = after;
        if (e.key === '/' && part === '分母') {
          mf.selection = [before, after];
          break;
        }
      }
    },
    true,
  );
  mf.addEventListener(
    'paste',
    (e) => {
      const pasted = e.clipboardData?.getData('text/plain')?.trim();
      if (!pasted || e.clipboardData.types.includes('application/x-latex')) return;
      if (
        pasted.length > 1024 ||
        /\\(?:html|href|url|style|class|include|css|require|unicode|def|newcommand)/i.test(pasted)
      ) {
        e.preventDefault();
        e.stopImmediatePropagation();
        toast('粘贴内容过长或含不支持的命令');
        return;
      }
      if (
        !pasted.includes('\\') &&
        mf.id === 'queryField' &&
        (!mf.value || mf.getValue(mf.selection) === mf.value)
      ) {
        e.preventDefault();
        e.stopImmediatePropagation();
        classic.plain.open(pasted);
        classic.plain.field.setSelectionRange(pasted.length, pasted.length);
        return;
      }
      if (pasted.includes('\\')) {
        e.preventDefault();
        e.stopImmediatePropagation();
        mf.insert(pasted.replace(/^\$+|\$+$/g, '').replace(/^\\[[(]|\\[\])]$/g, ''), {
          format: 'latex',
          selectionMode: 'after',
        });
      }
    },
    true,
  );
}

class TextEntry {
  constructor(owner) {
    this.owner = owner;
    this.field = $('#plain');
    this.enabled = false;
    this.id = 0;
    $('#linear').onclick = () => this.open();
    $('#typeset').onclick = () => this.close();
    this.field.oninput = (e) => {
      if (!e.isComposing) this.changed();
    };
    this.field.oncompositionend = () => this.changed();
    this.field.onkeydown = (e) => {
      if (e.isComposing) return;
      if (e.key === 'Enter') {
        e.preventDefault();
        this.submit();
      }
      if (e.key === 'Escape' && owner.busy) owner.cancel();
    };
    for (const [label, text] of [
      ['求和', 'sum x^n/n from n=1 to infinity'],
      ['积分', 'integrate sin(x) from 0 to pi'],
      ['求导', 'd/dx x^3'],
      ['极限', 'lim sin(x)/x as x -> 0'],
      ['方程', 'solve x^2-5x+6=0'],
      ['矩阵', 'det([1,2;3,4])'],
      ['不等式', 'solve x^2 <= 4'],
      ['统计', 'mean 1,2,3,4'],
    ]) {
      const b = btn(label, () => this.open(text));
      b.title = text;
      $('#phraseTools').append(b);
    }
  }
  show(enabled) {
    ++this.id;
    clearTimeout(this.timer);
    this.enabled = enabled;
    $('#formula').hidden = enabled;
    this.field.hidden = !enabled;
    $('#classic').classList.toggle('linear', enabled);
    $('#phraseTools').hidden = !enabled;
    $('#typeset').setAttribute('aria-pressed', String(!enabled));
    $('#linear').setAttribute('aria-pressed', String(enabled));
    if (enabled) $('#queryHint').textContent = '输入一行算式，或点击模板修改　 Enter 计算';
    else {
      $('#interpretation').hidden = true;
      $('#queryHint').textContent = '';
    }
  }
  open(text) {
    if (!this.enabled) {
      this.before = this.owner.mf.value;
      if (text === undefined && this.draft?.origin === this.before) text = this.draft.text;
      this.draft = null;
    }
    if (text === undefined && this.enabled) {
      this.field.focus();
      return;
    }
    this.show(true);
    this.field.value =
      text ?? (this.compiled === this.owner.latex ? this.original : this.owner.latex) ?? '';
    this.field.focus();
    this.field.select();
    this.changed();
  }
  changed() {
    ++this.id;
    this.owner.edited(this.field.value);
    clearTimeout(this.timer);
    const box = $('#interpretation');
    box.hidden = !this.field.value;
    box.textContent = '正在识别…';
    this.timer = setTimeout(() => this.parse(), 135);
  }
  async parse() {
    clearTimeout(this.timer);
    const id = ++this.id;
    const text = this.field.value.trim();
    if (!text) return '';
    const result = await api.preview(text).catch(() => ({ error: '暂时无法识别输入' }));
    if (id !== this.id || !this.enabled) return null;
    const box = $('#interpretation');
    box.hidden = false;
    box.replaceChildren();
    if (result.error) {
      box.append(make('span', 'error', result.error));
      return null;
    }
    box.append(make('small', '', '解析为'), math(result.latex));
    this.original = text;
    this.compiled = result.latex;
    return result.latex;
  }
  async submit() {
    const latex = await this.parse();
    if (!latex) {
      this.field.focus();
      return;
    }
    this.owner.latex = latex;
    this.owner.submit();
  }
  async close() {
    if (!this.enabled) {
      this.owner.mf.focus();
      return;
    }
    const text = this.field.value.trim();
    const latex = await this.parse();
    if (latex === null) {
      if (!this.enabled || text !== this.field.value.trim()) return;
      this.draft = { origin: this.before, text };
      this.owner.fill(this.before);
      toast('已保留未完成的文本，点「文本」可继续编辑');
      return;
    }
    this.owner.fill(latex || '');
  }
}
