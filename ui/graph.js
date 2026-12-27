'use strict';
class Plot {
  constructor(refresh) {
    this.refresh = refresh;
    this.canvas = document.getElementById('canvas');
    this.tip = document.getElementById('coord');
    this.ctx = this.canvas.getContext('2d');
    this.curves = [];
    this.view = { x: 0, y: 0, span: 11 };
    this.w = this.h = 1;
    const c = this.canvas;
    new ResizeObserver(() => this.resize()).observe(c);
    document.getElementById('zoomIn').onclick = () => this.zoom(0.72);
    document.getElementById('zoomOut').onclick = () => this.zoom(1 / 0.72);
    document.getElementById('home').onclick = () => {
      this.view = { x: 0, y: 0, span: 11 };
      this.changed();
    };
    c.addEventListener(
      'wheel',
      (e) => {
        e.preventDefault();
        this.zoom(Math.exp(Math.min(0.5, Math.max(-0.5, e.deltaY * 0.003))), e.offsetX, e.offsetY);
      },
      { passive: false },
    );
    c.onpointerdown = (e) => {
      this.drag = { a: e.clientX, b: e.clientY, ...this.view };
      c.setPointerCapture(e.pointerId);
    };
    c.onpointermove = (e) => {
      if (this.drag) {
        const { x, y, a, b } = this.drag;
        this.view.x = Math.max(-500000, Math.min(500000, x - (e.clientX - a) / this.scale));
        this.view.y = Math.max(-500000, Math.min(500000, y + (e.clientY - b) / this.scale));
        this.changed();
      } else this.trace(e.offsetX, e.offsetY);
    };
    c.onlostpointercapture = () => {
      this.drag = null;
    };
    c.onpointerleave = () => {
      this.tip.hidden = true;
      this.draw();
    };
    c.ondblclick = (e) => this.zoom(0.5, e.offsetX, e.offsetY);
  }
  get scale() {
    return this.w / this.view.span;
  }
  get range() {
    return {
      left: this.view.x - this.view.span * 0.66,
      right: this.view.x + this.view.span * 0.66,
      count: Math.min(2000, Math.max(500, Math.round(this.w * 2.4))),
    };
  }
  resize() {
    const { clientWidth: w, clientHeight: h } = this.canvas;
    if (!w || !h) return;
    this.w = w;
    this.h = h;
    const dpr = window.devicePixelRatio || 1;
    this.canvas.width = Math.round(w * dpr);
    this.canvas.height = Math.round(h * dpr);
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.changed();
  }
  changed() {
    this.tip.hidden = true;
    this.draw();
    clearTimeout(this.timer);
    this.timer = setTimeout(this.refresh, 90);
  }
  zoom(f, u = this.w / 2, v = this.h / 2) {
    const prev = 1 / this.scale;
    this.view.span = Math.min(1e5, Math.max(0.0001, this.view.span * f));
    this.view.x += (u - this.w / 2) * (prev - 1 / this.scale);
    this.view.y -= (v - this.h / 2) * (prev - 1 / this.scale);
    this.changed();
  }
  px(x) {
    return this.w / 2 + (x - this.view.x) * this.scale;
  }
  py(y) {
    return this.h / 2 - (y - this.view.y) * this.scale;
  }
  trace(u, v) {
    this.draw();
    const x = this.view.x + (u - this.w / 2) / this.scale;
    let distance = 32,
      best;
    for (const c of this.curves) {
      const k = ((x - c.left) / (c.right - c.left)) * (c.values.length - 1);
      const i = Math.floor(k),
        a = c.values[i],
        b = c.values[i + 1];
      if (a != null && b != null) {
        const y = a + (b - a) * (k - i),
          d = Math.abs(this.py(y) - v);
        if (d < distance) {
          distance = d;
          best = { x, y, color: c.color };
        }
      }
      for (const [hx, hy] of c.holes) {
        if (Math.hypot(u - this.px(hx), v - this.py(hy)) < 8) {
          best = { x: hx, y: hy, color: c.color, hole: true };
          distance = -1;
        }
      }
    }
    this.tip.hidden = !best;
    if (!best) return;
    const fmt = (n) => Number(n.toPrecision(5)).toString();
    this.tip.textContent =
      (best.hole ? t('hole') + ' ' : '≈ ') + '(' + fmt(best.x) + ', ' + fmt(best.y) + ')';
    this.tip.style.left = Math.max(5, Math.min(this.w - this.tip.offsetWidth - 6, u + 12)) + 'px';
    this.tip.style.top = Math.max(5, this.py(best.y) - 38) + 'px';
    if (!best.hole) this.dot(u, this.py(best.y), best.color, 'white', 5);
  }
  dot(u, v, fill, stroke, r = 4.5) {
    const g = this.ctx;
    g.beginPath();
    g.arc(u, v, r, 0, Math.PI * 2);
    g.fillStyle = fill;
    g.fill();
    g.strokeStyle = stroke;
    g.lineWidth = 2;
    g.stroke();
  }
  draw() {
    const g = this.ctx,
      { w, h, scale: s } = this;
    g.clearRect(0, 0, w, h);
    const axisX = this.px(0),
      axisY = this.py(0);
    const base = 10 ** Math.floor(Math.log10(45 / s));
    const step = base * [1, 2, 5, 10].find((x) => x * base * s >= 45);
    const grid = (spacing, major) => {
      g.lineWidth = 1;
      g.strokeStyle = major ? '#dfe3ec' : '#f1f3f8';
      g.fillStyle = '#777f97';
      g.font = '11px -apple-system, system-ui, sans-serif';
      g.beginPath();
      const line = (a, b, c, d) => {
        g.moveTo(a, b);
        g.lineTo(c, d);
      };
      const num = (i) => String(Number((i * spacing).toPrecision(10))).replace('-', '−');
      const l = Math.ceil((this.view.x - w / (2 * s)) / spacing);
      const b = Math.ceil((this.view.y - h / (2 * s)) / spacing);
      g.textAlign = 'center';
      g.textBaseline = 'top';
      for (let i = l; i <= l + w / (s * spacing); i++) {
        const u = Math.round(this.px(i * spacing)) + 0.5;
        line(u, 0, u, h);
        if (major && i !== 0 && u < w - 13)
          g.fillText(num(i), u, Math.max(4, Math.min(h - 16, axisY + 7)));
      }
      g.textAlign = 'right';
      g.textBaseline = 'middle';
      for (let i = b; i <= b + h / (s * spacing); i++) {
        const v = Math.round(this.py(i * spacing)) + 0.5;
        line(0, v, w, v);
        if (major && i !== 0 && v > 10)
          g.fillText(num(i), Math.max(31, Math.min(w - 5, axisX - 8)), v);
      }
      g.stroke();
    };
    grid(step / 5, false);
    grid(step, true);
    g.strokeStyle = '#8992a9';
    g.lineWidth = 1.2;
    g.beginPath();
    g.moveTo(axisX, 0);
    g.lineTo(axisX, h);
    g.moveTo(0, axisY);
    g.lineTo(w, axisY);
    g.stroke();
    g.fillText('0', axisX - 7, axisY + 12);
    g.font = 'italic 14px Georgia, serif';
    g.fillText('x', w - 9, axisY - 12);
    g.fillText('y', axisX + 16, 12);
    for (const c of this.curves) {
      g.beginPath();
      g.lineWidth = 2.65;
      g.lineJoin = 'round';
      g.lineCap = 'round';
      g.strokeStyle = c.color;
      let start = true;
      c.values.forEach((y, i) => {
        if (y == null) {
          start = true;
          return;
        }
        const u = this.px(c.left + ((c.right - c.left) * i) / (c.values.length - 1));
        const v = Math.max(-h * 4, Math.min(h * 5, this.py(y)));
        if (start) g.moveTo(u, v);
        else g.lineTo(u, v);
        start = false;
      });
      g.stroke();
      for (const [x, y] of c.holes) this.dot(this.px(x), this.py(y), '#fff', c.color);
    }
  }
}
