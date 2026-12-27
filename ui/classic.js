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
    attr(this.mf, 'aria-label', tr('queryExpression'));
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
      if (revision === this.revision) toast(tr('savePreferencesFailed'));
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
      tr('calculate'),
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
        [tr('polynomial'), 'x^3-3x+2', 'violet'],
        [tr('definiteIntegral'), '\\int_{0}^{1}x^2 e^x\\,dx', 'teal'],
        [tr('solve'), 'x^2-5x+6=0', 'orange'],
        [tr('limit'), '\\lim_{x\\to 0}\\frac{\\sin x}{x}', 'blue'],
        [tr('series'), '\\sum_{n=1}^{\\infty}\\frac{1}{n^2}', 'rose'],
        [tr('matrix'), '\\begin{bmatrix}2&1\\\\1&2\\end{bmatrix}', 'indigo'],
      ],
      [
        [tr('simplify'), '\\frac{x^2-1}{x-1}', 'violet'],
        [tr('higherDerivative'), '\\frac{d^2}{dx^2}\\sin(x)', 'teal'],
        [tr('complexRoots'), 'x^2+1=0', 'orange'],
        [tr('radicals'), '\\sqrt{48}+\\sqrt{27}', 'blue'],
        [tr('trig'), '\\sin\\left(\\frac{\\pi}{3}\\right)', 'rose'],
        [tr('functionSeries'), '\\sum_{n=1}^{+\\infty}x^{-n}', 'indigo'],
      ],
    ];
    const grid = $('#sampleGrid');
    grid.replaceChildren();
    for (const [name, latex, tint] of lists[this.samplePage]) {
      const b = btn('', () => this.use({ latex }), null, 'sample ' + tint);
      const tag = make('span', 'sample-title', name);
      tag.append(icon('upRight'));
      b.append(tag, math(latex));
      attr(b, 'title', () => t('exampleTitle', name()));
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
      make('h2', '', tr('recent')),
      btn(tr('allHistory'), () => this.history(), 'history'),
    );
    root.replaceChildren(head);
    for (const record of this.settings.history.slice(0, 3)) root.append(this.historyRow(record));
  }
  historyRow(row) {
    const b = btn('', () => this.use(row), null, 'history-item');
    b.append(
      math(row.latex),
      make('small', '', () => t(row.domain) + ' · ' + t('digits', row.digits)),
      icon('upRight'),
    );
    return b;
  }
  history() {
    const box = make('div', 'history-box');
    const records = this.settings.history;
    if (!records.length) box.append(make('p', 'hint', tr('emptyHistory')));
    else {
      const bar = make('div', 'section-title');
      bar.append(
        make('small', '', tr('historyCount', records.length)),
        btn(
          tr('clearHistory'),
          () => {
            modal(
              tr('clearHistoryTitle'),
              make('p', '', tr('clearHistoryConfirm')),
              () => {
                this.settings.history = [];
                this.remember();
                this.recent();
              },
              tr('clear'),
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
        tooltip(del, tr('deleteEntry'));
        line.append(this.historyRow(record), del);
        box.append(line);
      }
    }
    modal(tr('history'), box);
  }
  setBusy(busy) {
    this.busy = busy;
    const button = $('#submitQuery');
    button.replaceChildren(icon(busy ? 'stop' : 'forward'));
    attr(button, 'aria-label', tr(busy ? 'cancelCalculation' : 'calculate'));
    attr(button, 'title', tr(busy ? 'cancelShortcut' : 'submitShortcut'));
    button.classList.toggle('busy', busy);
  }
  cancel(show = true) {
    if (!this.busy) return;
    this.id++;
    api.cancel(seq);
    this.setBusy(false);
    if (show) this.message(tr('stopped'));
    else $('#queryMessage').hidden = true;
  }
  message(text, cls = '') {
    const box = $('#queryMessage');
    box.hidden = !text;
    setText(box, text || '');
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
      this.message(tr('queryLimit'), 'error');
      return;
    }
    if (this.busy) this.cancel(false);
    const id = ++this.id;
    this.setBusy(true);
    $('#explore').hidden = true;
    $('#queryResults').hidden = true;
    $('#classic').classList.add('has-answer');
    $('#classic').scrollTop = 0;
    this.message(tr('calculating'), 'loading');
    const reply = await this.send('calc');
    if (id !== this.id) return;
    const row = reply.rows?.[0];
    if (!row || row.error || (!row.exact && !row.text)) {
      this.setBusy(false);
      this.message(
        resultText(reply, 'error') || resultText(row, 'error') || tr('checkExpression'),
        'error',
      );
      $('#explore').hidden = false;
      return;
    }
    this.record();
    this.answer(row);
    this.message('');
    const pending = setTimeout(() => {
      if (id === this.id) this.message(tr('calculatingMore'), 'loading');
    }, 450);
    const extra = await this.send('details');
    clearTimeout(pending);
    if (id !== this.id) return;
    this.setBusy(false);
    this.message(extra.error ? tr('partialReport') : '');
    this.details(extra.cards || []);
  }
  copyButton(text) {
    const b = btn('', () => copy(text), 'copy', 'icon query-copy');
    tooltip(b, tr('copyLatex'));
    return b;
  }
  answer(row) {
    const root = $('#queryResults');
    root.replaceChildren();
    root.hidden = false;
    this.row = row;
    const box = make('section', 'answer-pod');
    const head = make('div', 'section-title');
    const labelId =
      {
        equation: 'solutions',
        inequality: 'inequalitySet',
        chain: 'inequalitySet',
        system: 'systemSolutions',
        ode: 'odeSolution',
        grad: 'gradient',
        gradient: 'gradient',
        jacobian: 'jacobian',
        hessian: 'hessian',
        partial: 'partialDerivative',
        divergence: 'divergence',
        curl: 'curl',
        laplacian: 'laplacian',
        linsolve: 'linearSolutions',
        eigenvalues: 'eigenvalues',
        eigenvectors: 'eigenvectors',
        charpoly: 'charpoly',
        nullspace: 'nullspace',
        rref: 'rref',
        domain: 'realDomain',
        range: 'range',
        minimize: 'minimum',
        maximize: 'maximum',
        critical: 'stationary',
        nint: 'numericIntegral',
        nsolve: 'numericRoot',
        leftlim: 'leftLimit',
        rightlim: 'rightLimit',
        laplace: 'laplace',
        invlaplace: 'inverseLaplace',
        apart: 'apart',
        solve: 'solutions',
        matrix: 'matrix',
        limit: 'limit',
        diff: 'derivative',
        int: 'integralResult',
        sum: 'sumResult',
        prod: 'product',
        series: 'seriesExpansion',
        check: 'check',
      }[row.kind] || 'result';
    head.append(make('h2', '', tr(row.infiniteSum ? 'infiniteSum' : labelId)));
    const tools = make('div', 'result-tools');
    const latex = this.latex;
    tools.append(
      btn(
        tr('transfer'),
        () => {
          if (doc.items.length >= 80) return toast(tr('workspaceFull'));
          this.switch('workbench');
          if (doc.items.length === 1 && !doc.items[0].latex) {
            doc.items[0] = item(latex);
            renderRows();
            schedule(0);
            focusRow(0);
          } else add(latex);
          toast(tr('transferred'));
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
    if (row.text) main.append(make('strong', '', resultText(row, 'text')));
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
        make('small', '', row.convergence ? tr('convergenceConditions') : tr('conditions')),
        math(row.guards),
      );
      box.append(restrictions);
    }
    if (row.note) box.append(make('p', 'hint', resultText(row, 'note')));
    root.append(box);
  }
  details(cards) {
    const root = $('#queryResults');
    // Promote a useful equivalent form over a duplicate of the input.
    if (this.row.kind === 'expr' && this.row.axis && !this.row.guards && !this.row.note) {
      const lead = cards.find((c) => c.titleId === 'factor' || c.titleId === 'expand');
      if (lead) {
        setText($('.answer-pod h2'), resultText(lead, 'title'));
        $('.primary-answer').replaceChildren(math(lead.latex));
        $('.answer-pod .result-tools .query-copy').replaceWith(this.copyButton(lead.latex));
        cards = cards.filter((c) => c !== lead);
      }
    }
    const priority = [
      'realInterval',
      'convergenceDomain',
      'radius',
      'partialSum',
      'ratio',
      'ratioOne',
      'expansionAtZero',
      'complexSolutions',
      'factor',
      'expand',
      'zeros',
      'approxSolutions',
      'stationary',
      'firstDerivative',
      'secondDerivative',
      'indefiniteIntegral',
      'continuity',
    ];
    const rank = (t) => (priority.includes(t) ? priority.indexOf(t) : 100);
    for (const c of cards.slice().sort((a, b) => rank(a.titleId) - rank(b.titleId))) {
      const pod = make('section', 'result-pod');
      pod.dataset.card = c.titleId;
      const content = make('div', 'analysis-content');
      if (c.latex) content.append(math(c.latex));
      if (c.text) content.append(make('span', 'analysis-note', resultText(c, 'text')));
      pod.append(make('h3', '', resultText(c, 'title')), content);
      if (c.latex) pod.append(this.copyButton(c.latex));
      root.append(pod);
    }
  }
}
