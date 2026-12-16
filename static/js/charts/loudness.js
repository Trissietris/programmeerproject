// Loudness over de tijd (short-term LUFS)
import { cssColor } from '../shared/colors.js';
import { MARGIN, axes, line, setup, timeAxis } from './canvas.js';

export function drawLoudness(canvas, d) {
  var c = setup(canvas); if (!c || !d.loudness.values.length) return;
  var ta = timeAxis(d.duration);
  var vals = d.loudness.values, lo = Math.floor((Math.min.apply(null, vals) - 2) / 3) * 3, hi = Math.ceil((Math.max.apply(null, vals) + 2) / 3) * 3;
  var yt = []; for (var v = lo; v <= hi; v += 3) yt.push(v);
  var a = axes(c, { xmap: ta.xmap, xticks: ta.xticks, xfmt: ta.xfmt, ymin: lo, ymax: hi, yticks: yt, yfmt: function (v) { return v; } });
  var pts = d.loudness.times.map(function (t, i) { return [a.X(t), a.Y(vals[i])]; });
  line(c.ctx, pts, cssColor('--accent'), true, a.Y(lo));
  // gemiddelde (integrated) loudness
  var y = a.Y(d.lufs);
  c.ctx.setLineDash([5, 4]); c.ctx.strokeStyle = cssColor('--muted'); c.ctx.lineWidth = 1;
  c.ctx.beginPath(); c.ctx.moveTo(MARGIN.l, y); c.ctx.lineTo(c.w - MARGIN.r, y); c.ctx.stroke(); c.ctx.setLineDash([]);
  c.ctx.fillStyle = cssColor('--muted'); c.ctx.textAlign = 'right'; c.ctx.textBaseline = 'bottom';
  c.ctx.fillText('gemiddeld ' + d.lufs.toFixed(1) + ' LUFS', c.w - MARGIN.r - 4, y - 3);
}
