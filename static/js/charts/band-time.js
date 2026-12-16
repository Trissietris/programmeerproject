// Energie per frequentiegebied over de tijd (laag, midden, hoog)
import { cssColor } from '../shared/colors.js';
import { MARGIN, axes, line, setup, timeAxis } from './canvas.js';

export function drawBandTime(canvas, d) {
  var c = setup(canvas); if (!c) return;
  var ta = timeAxis(d.duration);
  var a = axes(c, { xmap: ta.xmap, xticks: ta.xticks, xfmt: ta.xfmt, ymin: -60, ymax: 12, yticks: [-60, -45, -30, -15, 0], yfmt: function (v) { return v; } });
  var series = [
    { key: 'low', color: cssColor('--accent'), label: 'Laag (< 120 Hz)' },
    { key: 'mid', color: cssColor('--ok'), label: 'Midden (120 Hz - 2 kHz)' },
    { key: 'high', color: cssColor('--warn'), label: 'Hoog (> 2 kHz)' }
  ];
  series.forEach(function (s) {
    var v = d.band_time[s.key], n = v.length;
    line(c.ctx, v.map(function (y, i) { return [a.X(i / (n - 1) * d.duration), a.Y(y)]; }), s.color, false);
  });
  c.ctx.textAlign = 'left'; c.ctx.textBaseline = 'middle';
  var x = MARGIN.l + 10;
  series.forEach(function (s) {
    c.ctx.fillStyle = s.color; c.ctx.fillRect(x, MARGIN.t + 5, 10, 10);
    c.ctx.fillStyle = cssColor('--ink'); c.ctx.fillText(s.label, x + 15, MARGIN.t + 10);
    x += 15 + c.ctx.measureText(s.label).width + 18;
  });
}
