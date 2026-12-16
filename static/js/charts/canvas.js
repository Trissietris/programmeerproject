// Het gemeenschappelijke gereedschap van alle grafieken: canvas voorbereiden, assen, lijnen en de tijdas.
import { cssColor } from '../shared/colors.js';
import { fmtTime } from '../shared/format.js';

export var MARGIN = { l: 46, r: 14, t: 12, b: 28 };

export function setup(canvas) {
  if (!canvas) return null;
  var dpr = window.devicePixelRatio || 1;
  var w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return null;                      // tab is verborgen
  canvas.width = w * dpr;
  canvas.height = h * dpr;
  var ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  ctx.font = '11px ' + (cssColor('--font') || 'sans-serif');
  return { ctx: ctx, w: w, h: h };
}

// Gemeenschappelijk assenstelsel. Geeft functies om data naar pixels te zetten.
export function axes(c, o) {
  var ctx = c.ctx, pw = c.w - MARGIN.l - MARGIN.r, ph = c.h - MARGIN.t - MARGIN.b;
  var X = function (v) { return MARGIN.l + o.xmap(v) * pw; };
  var Y = function (v) { return MARGIN.t + (1 - (v - o.ymin) / (o.ymax - o.ymin)) * ph; };
  ctx.strokeStyle = cssColor('--line');
  ctx.fillStyle = cssColor('--muted');
  ctx.lineWidth = 1;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'right';
  o.yticks.forEach(function (v) {
    var y = Math.round(Y(v)) + 0.5;
    ctx.beginPath(); ctx.moveTo(MARGIN.l, y); ctx.lineTo(c.w - MARGIN.r, y); ctx.stroke();
    ctx.fillText(o.yfmt ? o.yfmt(v) : v, MARGIN.l - 8, y);
  });
  ctx.textBaseline = 'top';
  ctx.textAlign = 'center';
  o.xticks.forEach(function (v) {
    var x = Math.round(X(v)) + 0.5;
    ctx.beginPath(); ctx.moveTo(x, MARGIN.t); ctx.lineTo(x, MARGIN.t + ph); ctx.stroke();
    ctx.fillText(o.xfmt(v), x, MARGIN.t + ph + 8);
  });
  return { X: X, Y: Y, pw: pw, ph: ph };
}

export function line(ctx, pts, color, fill, baseY) {
  ctx.beginPath();
  pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
  ctx.strokeStyle = color; ctx.lineWidth = 1.5; ctx.lineJoin = 'round'; ctx.stroke();
  if (fill) {
    ctx.lineTo(pts[pts.length - 1][0], baseY); ctx.lineTo(pts[0][0], baseY); ctx.closePath();
    ctx.globalAlpha = 0.14; ctx.fillStyle = color; ctx.fill(); ctx.globalAlpha = 1;
  }
}

// Tekst met een vlakje erachter, zodat lijnen er niet doorheen lopen
export function label(ctx, text, x, y, color) {
  var w = ctx.measureText(text).width, left = ctx.textAlign === 'right' ? x - w : ctx.textAlign === 'center' ? x - w / 2 : x;
  ctx.fillStyle = cssColor('--panel'); ctx.fillRect(left - 3, y - 8, w + 6, 16);
  ctx.fillStyle = color; ctx.fillText(text, x, y);
}

export function timeAxis(duration) {
  var step = duration > 240 ? 60 : duration > 120 ? 30 : duration > 40 ? 15 : 5;
  var ticks = [];
  for (var t = 0; t <= duration; t += step) ticks.push(t);
  return { xmap: function (v) { return v / duration; }, xticks: ticks, xfmt: fmtTime };
}
