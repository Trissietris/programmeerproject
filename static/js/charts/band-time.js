// Energie per frequentiegebied over de tijd (laag, midden, hoog)
import { cssColor } from '../shared/colors.js';
import { MARGIN, axes, label, line, setup, timeAxis } from './canvas.js';

// Glijdend gemiddelde over een paar seconden. De ruwe meting springt bij elke kick op en neer,
// dan zie je door de bomen het bos niet meer. We middelen het vermogen (niet de dB's), dat klopt beter met wat je hoort.
function smooth(db, half) {
  var pow = db.map(function (v) { return Math.pow(10, v / 10); });
  var out = [], sum = 0, lo = 0, hi = -1;
  for (var i = 0; i < pow.length; i++) {
    while (hi < Math.min(pow.length - 1, i + half)) sum += pow[++hi];
    while (lo < i - half) sum -= pow[lo++];
    out.push(Math.max(-60, 10 * Math.log10(Math.max(sum / (hi - lo + 1), 1e-9))));
  }
  return out;
}

export function drawBandTime(canvas, d) {
  var c = setup(canvas); if (!c) return;
  var ta = timeAxis(d.duration);
  var a = axes(c, { xmap: ta.xmap, xticks: ta.xticks, xfmt: ta.xfmt, ymin: -60, ymax: 12, yticks: [-60, -45, -30, -15, 0], yfmt: function (v) { return v; } });
  var series = [
    { key: 'low', color: cssColor('--accent'), label: 'Laag < 120 Hz', fill: true },
    { key: 'mid', color: cssColor('--ink'), label: 'Midden 120 Hz-2 kHz' },
    { key: 'high', color: cssColor('--warn'), label: 'Hoog > 2 kHz' }
  ];
  var n = d.band_time.low.length;
  var seconds = Math.min(8, Math.max(1.5, d.duration / 45));          // lengte van het gemiddelde
  var half = Math.max(1, Math.round(seconds / d.duration * n / 2));
  series.forEach(function (s) {
    var v = smooth(d.band_time[s.key], half);
    line(c.ctx, v.map(function (y, i) { return [a.X(i / (n - 1) * d.duration), a.Y(y)]; }), s.color, s.fill, a.Y(-60));
  });
  c.ctx.textAlign = 'left'; c.ctx.textBaseline = 'middle';
  var x = MARGIN.l + 8, w = series.reduce(function (t, s) { return t + 33 + c.ctx.measureText(s.label).width; }, 0);
  c.ctx.fillStyle = cssColor('--panel'); c.ctx.fillRect(x - 4, MARGIN.t, w - 4, 17);
  series.forEach(function (s) {
    c.ctx.fillStyle = s.color; c.ctx.fillRect(x, MARGIN.t + 7, 12, 3);
    label(c.ctx, s.label, x + 17, MARGIN.t + 9, cssColor('--ink'));
    x += 33 + c.ctx.measureText(s.label).width;
  });
}
