// Gemiddeld spectrum op een logaritmische frequentie-as
import { cssColor } from '../shared/colors.js';
import { fmtHz } from '../shared/format.js';
import { MARGIN, axes, line, setup } from './canvas.js';

export function drawSpectrum(canvas, d) {
  var c = setup(canvas); if (!c) return;
  var lmin = Math.log10(20), lmax = Math.log10(20000);
  var xt = c.w < 420 ? [20, 100, 500, 2000, 10000] : [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];   // smal: minder labels
  var a = axes(c, { xmap: function (f) { return (Math.log10(f) - lmin) / (lmax - lmin); }, xticks: xt, xfmt: fmtHz,
                    ymin: -80, ymax: 0, yticks: [-80, -60, -40, -20, 0], yfmt: function (v) { return v; } });
  var f = d.avg_spectrum.freqs, db = d.avg_spectrum.db;
  line(c.ctx, f.map(function (x, i) { return [a.X(x), a.Y(db[i])]; }), cssColor('--accent'), true, a.Y(-80));
  // bandgrenzen van de analyse
  c.ctx.setLineDash([3, 4]); c.ctx.strokeStyle = cssColor('--muted'); c.ctx.lineWidth = 1;
  [60, 120, 500, 2000, 6000].forEach(function (hz) {
    var x = Math.round(a.X(hz)) + 0.5;
    c.ctx.beginPath(); c.ctx.moveTo(x, MARGIN.t); c.ctx.lineTo(x, MARGIN.t + a.ph); c.ctx.stroke();
  });
  c.ctx.setLineDash([]);
}
