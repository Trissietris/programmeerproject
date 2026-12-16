// Spectrogram: tijd naar rechts, frequentie omhoog (logaritmisch), kleur is energie
import { cssColor } from '../shared/colors.js';
import { fmtHz, fmtTime } from '../shared/format.js';
import { MARGIN, setup, timeAxis } from './canvas.js';

// Kleurenschaal voor het spectrogram (donker naar licht)
var RAMP = [[0, [13, 8, 41]], [0.3, [74, 29, 145]], [0.55, [190, 55, 110]], [0.8, [250, 140, 50]], [1, [252, 235, 160]]];
function ramp(t) {
  for (var i = 1; i < RAMP.length; i++) {
    if (t <= RAMP[i][0]) {
      var a = RAMP[i - 1], b = RAMP[i], k = (t - a[0]) / (b[0] - a[0]);
      return [0, 1, 2].map(function (j) { return Math.round(a[1][j] + (b[1][j] - a[1][j]) * k); });
    }
  }
  return RAMP[RAMP.length - 1][1];
}

export function drawSpectrogram(canvas, d) {
  var c = setup(canvas); if (!c) return;
  var bins = d.spectro.bins, frames = d.spectro.frames;
  var raw = atob(d.spectro.image_b64);
  var off = document.createElement('canvas'); off.width = frames; off.height = bins;
  var octx = off.getContext('2d'), data = octx.createImageData(frames, bins);
  for (var y = 0; y < bins; y++) {
    for (var x = 0; x < frames; x++) {
      var col = ramp(raw.charCodeAt((bins - 1 - y) * frames + x) / 255), p = (y * frames + x) * 4;
      data.data[p] = col[0]; data.data[p + 1] = col[1]; data.data[p + 2] = col[2]; data.data[p + 3] = 255;
    }
  }
  octx.putImageData(data, 0, 0);
  var pw = c.w - MARGIN.l - MARGIN.r, ph = c.h - MARGIN.t - MARGIN.b;
  c.ctx.imageSmoothingEnabled = true;
  c.ctx.imageSmoothingQuality = 'high';
  c.ctx.drawImage(off, MARGIN.l, MARGIN.t, pw, ph);
  // frequentie-as: de rijen staan op log-schaal, dus zoek de rij die bij de frequentie hoort
  c.ctx.fillStyle = cssColor('--muted'); c.ctx.textAlign = 'right'; c.ctx.textBaseline = 'middle';
  [50, 100, 200, 500, 1000, 2000, 5000, 10000].forEach(function (hz) {
    var row = 0; while (row < bins - 1 && d.spectro.freqs[row] < hz) row++;
    var yy = MARGIN.t + (1 - (row + 0.5) / bins) * ph;
    c.ctx.fillText(fmtHz(hz), MARGIN.l - 8, yy);
    c.ctx.fillRect(MARGIN.l - 4, Math.round(yy), 4, 1);
  });
  var ta = timeAxis(d.duration);
  c.ctx.textAlign = 'center'; c.ctx.textBaseline = 'top';
  ta.xticks.forEach(function (t) { c.ctx.fillText(fmtTime(t), MARGIN.l + ta.xmap(t) * pw, MARGIN.t + ph + 8); });
}
