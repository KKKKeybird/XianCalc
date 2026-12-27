'use strict';
// Shared buttons, math rendering and the desktop bridge are initialized in main.js.
class ClassicQuery {
  constructor(preferences) {
    this.settings = { view: 'classic', history: [], digits: 12, domain: 'real', ...preferences };
    this.revision = 0;
    this.id = 0;
    this.busy = false;
    this.latex = '';
    this.samplePage = 0;
    this.mf = new MathfieldElement();
    this.mf.setAttribute('id', 'queryField');
    this.mf.setAttribute('aria-label', '查询表达式');
    $('#formula').classList.add('empty');
    $('#formula').append(this.mf);
    configureField(this.mf);
    this.plain = new TextEntry(this);
    this.mf.addEventListener('input', () => {
      if (!this.plain.enabled && this.latex !== this.mf.value.trim()) this.edited(this.mf.value);
    });
    this.mf.addEventListener(
      'keydown',
      (event) => {
        if (event.isComposing) return;
        if (event.key === 'Enter' && !event.shiftKey) {
          event.preventDefault();
          event.stopImmediatePropagation();
          this.edited(this.mf.value);
          this.submit();
        } else if (event.key === 'Escape' && this.busy) {
          event.preventDefault();
          this.cancel();
        }
      },
      true,
    );
    $('#classicMode').onclick = () => this.switch('classic');
    $('#workMode').onclick = () => this.switch('workbench');
    $('#history').onclick = () => this.history();
    $('#querySource').onclick = () => this.source();
    $('#submitQuery').onclick = () =>
      this.busy ? this.cancel() : this.plain.enabled ? this.plain.submit() : this.submit();
    $('#submitQuery').onpointerdown = (e) => e.preventDefault();
    $('#clearQuery').onclick = () => (this.plain.enabled ? this.plain.open('') : this.fill(''));
    $('#moreExamples').onclick = () => {
      this.samplePage = 1 - this.samplePage;
      this.examples();
    };
    this.examples();
    this.recent();
  }
  get visible() {
    return this.settings.view === 'classic';
  }
  remember() {
    const revision = ++this.revision;
    api.save_preferences(this.settings, revision).catch(() => {
      if (revision === this.revision) toast('查询偏好未能保存到本机');
    });
  }
  switch(view, initial = false) {
    if (!initial && this.settings.view === view) return;
    $('#popover').hidden = true;
    if (window.mathVirtualKeyboard?.visible) window.mathVirtualKeyboard.hide();
    this.settings.view = view;
    document.body.dataset.mode = view;
    $('#classic').hidden = !this.visible;
    $('main').hidden = this.visible;
    $('#classicMode').setAttribute('aria-pressed', String(this.visible));
    $('#workMode').setAttribute('aria-pressed', String(!this.visible));
    if (this.visible) {
      // Ignore outstanding worksheet results; don't recalculate hidden plots.
      if (!initial) {
        clearTimeout(debounce);
        generation++;
        analysisId++;
        graphId++;
        if (running || analyzing) {
          api.cancel(seq);
          dirty = true;
        }
        running = analyzing = false;
        status();
      }
      $('#queryDock').prepend($('#dock'));
      document.body.classList.remove('pending-view', 'overlay');
      requestAnimationFrame(() => {
        if (this.visible) (this.plain.enabled ? this.plain.field : this.mf).focus();
      });
    } else {
      if (this.busy) this.cancel(false);
      $('#sheet').append($('#dock'));
      if (!fields.length) {
        setDoc(doc, false);
      } else if (dirty) {
        schedule(0, false);
      } else {
        updateGraph();
        analyze();
      }
      requestAnimationFrame(() => {
        if (this.visible) return;
        plot.resize();
        if (!current().latex) focusRow(doc.active);
      });
    }
    title();
    if (!initial) this.remember();
  }
  async source() {
    const source = this.plain.enabled ? await this.plain.parse() : this.latex;
    if (source === null) {
      this.plain.field.focus();
      return;
    }
    editLatex(
      source,
      (latex) => {
        this.fill(latex);
        if (latex) this.submit();
      },
      '计算',
    );
  }
  edited(text) {
    if (this.busy) this.cancel(false);
    this.latex = text.trim();
    $('#clearQuery').hidden = !this.latex;
    $('#formula').classList.toggle('empty', !this.latex);
    $('#queryMessage').hidden = true;
    const hadResult = !$('#queryResults').hidden;
    $('#queryResults').hidden = true;
    // Keep the input stationary while editing a previous result.
    if (!this.latex) {
      $('#classic').classList.remove('has-answer');
      $('#classic').scrollTop = 0;
    } else if (hadResult) $('#classic').scrollTop = 0;
    $('#explore').hidden = false;
  }
  fill(latex) {
    if (this.plain.enabled) this.plain.show(false);
    this.mf.setValue(latex, { silenceNotifications: true });
    this.edited(latex);
    this.mf.focus();
    this.mf.position = this.mf.lastOffset;
  }
  updateOptions(domain, digits) {
    this.settings.domain = domain;
    this.settings.digits = digits;
    title();
    this.remember();
    if (this.latex && (!$('#queryResults').hidden || !$('#queryMessage').hidden)) this.submit();
  }
  use(row) {
    if ($('#dialog').open) $('#dialog').close();
    if (row.domain) {
      this.settings.domain = row.domain;
      this.settings.digits = row.digits;
      title();
    }
    this.fill(row.latex);
    this.submit();
  }
  examples() {
    const lists = [
      [
        ['多项式', 'x^3-3x+2', 'violet'],
        ['定积分', '\\int_{0}^{1}x^2 e^x\\,dx', 'teal'],
        ['解方程', 'x^2-5x+6=0', 'orange'],
        ['极限', '\\lim_{x\\to 0}\\frac{\\sin x}{x}', 'blue'],
        ['级数', '\\sum_{n=1}^{\\infty}\\frac{1}{n^2}', 'rose'],
        ['矩阵', '\\begin{bmatrix}2&1\\\\1&2\\end{bmatrix}', 'indigo'],
      ],
      [
        ['化简', '\\frac{x^2-1}{x-1}', 'violet'],
        ['高阶导数', '\\frac{d^2}{dx^2}\\sin(x)', 'teal'],
        ['复数解', 'x^2+1=0', 'orange'],
        ['根式', '\\sqrt{48}+\\sqrt{27}', 'blue'],
        ['三角函数', '\\sin\\left(\\frac{\\pi}{3}\\right)', 'rose'],
        ['函数级数', '\\sum_{n=1}^{+\\infty}x^{-n}', 'indigo'],
      ],
    ];
    const grid = $('#sampleGrid');
    grid.replaceChildren();
    for (const [name, latex, tint] of lists[this.samplePage]) {
      const b = btn('', () => this.use({ latex }), null, 'sample ' + tint);
      const tag = make('span', 'sample-title', name);
      tag.append(icon('upRight'));
      b.append(tag, math(latex));
      b.title = '计算' + name + '示例';
      grid.append(b);
    }
  }
  record() {
    const { digits, domain, history } = this.settings;
    const latex = this.latex;
    this.settings.history = [
      { latex, domain, digits },
      ...history.filter((r) => r.latex !== latex || r.domain !== domain || r.digits !== digits),
    ].slice(0, 24);
    this.remember();
    this.recent();
  }
  recent() {
    const root = $('#recent');
    root.hidden = !this.settings.history.length;
    if (root.hidden) {
      root.replaceChildren();
      return;
    }
    const head = make('div', 'section-title');
    head.append(
      make('h2', '', '最近查询'),
      btn('全部记录', () => this.history(), 'history'),
    );
    root.replaceChildren(head);
    for (const record of this.settings.history.slice(0, 3)) root.append(this.historyRow(record));
  }
  historyRow(row) {
    const b = btn('', () => this.use(row), null, 'history-item');
    b.append(
      math(row.latex),
      make('small', '', (row.domain === 'real' ? '实数' : '复数') + ' · ' + row.digits + ' 位'),
      icon('upRight'),
    );
    return b;
  }
  history() {
    const box = make('div', 'history-box');
    const records = this.settings.history;
    if (!records.length)
      box.append(make('p', 'hint', '还没有查询记录。计算成功后会在本机保留最近 24 条。'));
    else {
      const bar = make('div', 'section-title');
      bar.append(
        make('small', '', '仅保存在本机 · ' + records.length + ' 条'),
        btn(
          '清空记录',
          () => {
            modal(
              '清空查询历史',
              make('p', '', '将移除本机上的所有查询记录，工作台内容会保留。'),
              () => {
                this.settings.history = [];
                this.remember();
                this.recent();
              },
              '清空',
            );
          },
          'trash',
          'danger',
        ),
      );
      box.append(bar);
      for (const record of records) {
        const line = make('div', 'history-line');
        const del = btn(
          '',
          () => {
            this.settings.history = this.settings.history.filter((r) => r !== record);
            this.remember();
            this.recent();
            this.history();
          },
          'close',
          'icon',
        );
        del.title = '删除这条记录';
        del.setAttribute('aria-label', del.title);
        line.append(this.historyRow(record), del);
        box.append(line);
      }
    }
    modal('查询历史', box);
  }
  setBusy(busy) {
    this.busy = busy;
    const button = $('#submitQuery');
    button.replaceChildren(icon(busy ? 'stop' : 'forward'));
    button.setAttribute('aria-label', busy ? '取消计算' : '计算');
    button.title = busy ? '取消计算 · Esc' : '计算 · Enter';
    button.classList.toggle('busy', busy);
  }
  cancel(show = true) {
    if (!this.busy) return;
    this.id++;
    api.cancel(seq);
    this.setBusy(false);
    if (show) this.message('已停止计算。按 Enter 可重试。');
    else $('#queryMessage').hidden = true;
  }
  message(text, cls = '') {
    const box = $('#queryMessage');
    box.hidden = !text;
    box.textContent = text || '';
    box.className = cls;
  }
  send(action) {
    return request(action, {
      query: true,
      items: [{ latex: this.latex, mode: 'query' }],
      digits: this.settings.digits,
      domain: this.settings.domain,
    });
  }
  async submit() {
    if (this.latex.includes('\\placeholder')) {
      this.mf.focus();
      nextSlot(this.mf);
      return;
    }
    if (!this.latex) {
      this.mf.focus();
      return;
    }
    if (this.latex.length > 1024) {
      this.message('单次查询最多 1024 个字符。', 'error');
      return;
    }
    if (this.busy) this.cancel(false);
    const id = ++this.id;
    this.setBusy(true);
    $('#explore').hidden = true;
    $('#queryResults').hidden = true;
    $('#classic').classList.add('has-answer');
    $('#classic').scrollTop = 0;
    this.message('正在计算…', 'loading');
    const reply = await this.send('calc');
    if (id !== this.id) return;
    const row = reply.rows?.[0];
    if (!row || row.error || (!row.exact && !row.text)) {
      this.setBusy(false);
      this.message(reply.error || row?.error || '请检查表达式是否完整。', 'error');
      $('#explore').hidden = false;
      return;
    }
    this.record();
    this.answer(row);
    this.message('');
    const pending = setTimeout(() => {
      if (id === this.id) this.message('正在计算更多结果…', 'loading');
    }, 450);
    const extra = await this.send('details');
    clearTimeout(pending);
    if (id !== this.id) return;
    this.setBusy(false);
    this.message(extra.error ? '已保留主要结果，附加分析未完成。' : '');
    this.details(extra.cards || []);
  }
  copyButton(text) {
    const b = btn('', () => copy(text), 'copy', 'icon query-copy');
    b.title = '复制 LaTeX';
    b.setAttribute('aria-label', b.title);
    return b;
  }
  answer(row) {
    const root = $('#queryResults');
    root.replaceChildren();
    root.hidden = false;
    this.row = row;
    const box = make('section', 'answer-pod');
    const head = make('div', 'section-title');
    const label =
      {
        equation: '方程解',
        inequality: '不等式解集',
        chain: '不等式解集',
        system: '方程组解集',
        ode: '微分方程解',
        grad: '梯度',
        gradient: '梯度',
        jacobian: '雅可比矩阵',
        hessian: '海森矩阵',
        partial: '偏导数',
        divergence: '散度',
        curl: '旋度',
        laplacian: '拉普拉斯算子',
        linsolve: '线性方程组解集',
        eigenvalues: '特征值',
        eigenvectors: '特征值与特征向量',
        charpoly: '特征多项式',
        nullspace: '零空间基',
        rref: '行最简形',
        domain: '实数定义域',
        range: '值域',
        minimize: '最小值与最小值点',
        maximize: '最大值与最大值点',
        critical: '驻点横坐标',
        nint: '数值积分',
        nsolve: '数值根',
        leftlim: '左极限',
        rightlim: '右极限',
        laplace: '拉普拉斯变换',
        invlaplace: '逆拉普拉斯变换',
        apart: '部分分式',
        solve: '方程解',
        matrix: '矩阵',
        limit: '极限',
        diff: '导数',
        int: '积分结果',
        sum: '求和结果',
        prod: '乘积',
        series: '级数展开',
        check: '关系验证',
      }[row.kind] || '结果';
    head.append(make('h2', '', row.infiniteSum ? '无穷和' : label));
    const tools = make('div', 'result-tools');
    const latex = this.latex;
    tools.append(
      btn(
        '添加到工作台',
        () => {
          if (doc.items.length >= 80) return toast('工作台已达 80 行上限');
          this.switch('workbench');
          if (doc.items.length === 1 && !doc.items[0].latex) {
            doc.items[0] = item(latex);
            renderRows();
            schedule(0);
            focusRow(0);
          } else add(latex);
          toast('已添加原式，按工作台的变量和数域重新计算');
        },
        'layout',
        'transfer',
      ),
    );
    if (row.exact)
      tools.append(this.copyButton(row.exact + (row.guards ? ',\\quad ' + row.guards : '')));
    head.append(tools);
    box.append(head);
    const main = make('div', 'primary-answer');
    if (row.text) main.append(make('strong', '', row.text));
    else main.append(math(row.exact));
    box.append(main);
    if (row.approx) {
      const value = make('div', 'decimal-answer');
      value.append(math('\\approx\\;' + row.approx), this.copyButton(row.approx));
      box.append(value);
    }
    if (row.guards) {
      const restrictions = make('div', 'query-conditions');
      restrictions.append(
        make('small', '', row.convergence ? '收敛条件' : '成立条件'),
        math(row.guards),
      );
      box.append(restrictions);
    }
    if (row.note) box.append(make('p', 'hint', row.note));
    root.append(box);
  }
  details(cards) {
    const root = $('#queryResults');
    // Promote a useful equivalent form over a duplicate of the input.
    if (this.row.kind === 'expr' && this.row.axis && !this.row.guards && !this.row.note) {
      const lead = cards.find((c) => c.title === '因式分解' || c.title === '展开');
      if (lead) {
        $('.answer-pod h2').textContent = lead.title;
        $('.primary-answer').replaceChildren(math(lead.latex));
        $('.answer-pod .result-tools .query-copy').replaceWith(this.copyButton(lead.latex));
        cards = cards.filter((c) => c !== lead);
      }
    }
    const priority = [
      '实数收敛区间',
      '收敛域',
      '中心与收敛半径',
      '部分和',
      '公比',
      '公比为 1',
      '闭式在零点的展开',
      '在复数域中求解',
      '因式分解',
      '展开',
      '零点',
      '解的近似值',
      '驻点横坐标',
      '一阶导数',
      '二阶导数',
      '不定积分',
      '实数连续区间',
    ];
    const rank = (t) => (priority.includes(t) ? priority.indexOf(t) : 100);
    for (const c of cards.slice().sort((a, b) => rank(a.title) - rank(b.title))) {
      const pod = make('section', 'result-pod');
      const content = make('div', 'analysis-content');
      if (c.latex) content.append(math(c.latex));
      if (c.text) content.append(make('span', 'analysis-note', c.text));
      pod.append(make('h3', '', c.title), content);
      if (c.latex) pod.append(this.copyButton(c.latex));
      root.append(pod);
    }
  }
}
