// Stereo-vectorscoop: horizontaal zijsignaal, verticaal midden
import { cssColor } from '../shared/colors.js';
import { setup } from './canvas.js';

export function drawScope(canvas, d) {
  var c = setup(canvas); if (!c || !d.scope) return;
  var cx = c.w / 2, cy = c.h / 2, r = Math.min(cx, cy) - 22, ctx = c.ctx;
  ctx.strokeStyle = cssColor('--line'); ctx.lineWidth = 1;
  [1, 0.5].forEach(function (k) { ctx.beginPath(); ctx.arc(cx, cy, r * k, 0, Math.PI * 2); ctx.stroke(); });
  ctx.beginPath(); ctx.moveTo(cx, cy - r); ctx.lineTo(cx, cy + r); ctx.moveTo(cx - r, cy); ctx.lineTo(cx + r, cy); ctx.stroke();
  var q = r * Math.SQRT1_2;
  ctx.setLineDash([3, 4]);
  ctx.beginPath(); ctx.moveTo(cx - q, cy - q); ctx.lineTo(cx + q, cy + q); ctx.moveTo(cx + q, cy - q); ctx.lineTo(cx - q, cy + q); ctx.stroke();
  ctx.setLineDash([]);
  ctx.globalAlpha = 0.35; ctx.fillStyle = cssColor('--accent');
  d.scope.forEach(function (p) { ctx.fillRect(cx + p[0] * r - 1, cy - p[1] * r - 1, 2, 2); });
  ctx.globalAlpha = 1;
  ctx.fillStyle = cssColor('--muted'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText('mono', cx, cy - r - 10);
  ctx.fillText('L', cx - q - 10, cy - q - 6);
  ctx.fillText('R', cx + q + 10, cy - q - 6);
}
