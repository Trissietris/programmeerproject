// Toonhoogteverdeling (chroma)
import { cssColor } from '../shared/colors.js';
import { setup } from './canvas.js';

export function drawChroma(canvas, d) {
  var c = setup(canvas); if (!c || !d.key) return;
  var vals = d.key.chroma, n = vals.length, pw = c.w - 20, ph = c.h - 34;
  var bw = pw / n;
  c.ctx.textAlign = 'center'; c.ctx.textBaseline = 'top';
  for (var i = 0; i < n; i++) {
    var h = Math.max(2, vals[i] * ph), x = 10 + i * bw + bw * 0.15, y = 8 + ph - h;
    c.ctx.fillStyle = i === d.key.tonic ? cssColor('--accent') : cssColor('--wave');
    c.ctx.beginPath();
    if (c.ctx.roundRect) c.ctx.roundRect(x, y, bw * 0.7, h, 3); else c.ctx.rect(x, y, bw * 0.7, h);
    c.ctx.fill();
    c.ctx.fillStyle = i === d.key.tonic ? cssColor('--ink') : cssColor('--muted');
    c.ctx.fillText(d.key.notes[i], 10 + i * bw + bw / 2, 8 + ph + 8);
  }
}
