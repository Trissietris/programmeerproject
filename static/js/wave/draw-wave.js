// Tekent een golfvorm op een <canvas>: een gevulde, gespiegelde vorm op de pixelresolutie van het scherm.
// Twee lagen, zoals in een DAW: de pieken (lichte laag) en de RMS, de "body" van het geluid (volle laag).

// Waarde op kolom i van `cols`. Veel data: neem het maximum (of gemiddelde) van het stukje.
// Weinig data (bijv. 100 punten op een breed canvas): vloeiend interpoleren (Catmull-Rom).
function sampleAt(data, i, cols, mode) {
  var n = data.length;
  if (n >= cols) {
    var a = Math.floor(i / cols * n), b = Math.max(a + 1, Math.floor((i + 1) / cols * n));
    var best = 0, sum = 0;
    for (var j = a; j < b && j < n; j++) { best = Math.max(best, data[j]); sum += data[j]; }
    return mode === 'mean' ? sum / (b - a) : best;
  }
  var pos = i / (cols - 1) * (n - 1), i1 = Math.floor(pos), f = pos - i1;
  var p0 = data[Math.max(0, i1 - 1)], p1 = data[i1], p2 = data[Math.min(n - 1, i1 + 1)], p3 = data[Math.min(n - 1, i1 + 2)];
  var v = 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f);
  return Math.max(0, v);
}

// opts.pixel: grootte van een LCD-pixel in schermpixels. Dan tekenen we op lage resolutie en maken we
// de randen hard (geen anti-aliasing), zodat het eruitziet als een oud LCD-schermpje.
export function drawWave(canvas, data, color, opts) {
  opts = opts || {};
  var dpr = opts.pixel ? 1 / opts.pixel : (window.devicePixelRatio || 1);
  var w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;                                   // verborgen (bijv. een andere tab)
  canvas.width = Math.round(w * dpr);
  canvas.height = Math.round(h * dpr);
  var ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);

  var padX = 12, padY = 10, mid = h / 2, amp = mid - padY;
  var cols = Math.max(2, Math.round((w - padX * 2) * dpr / (opts.pixel ? 1 : 2)));   // een punt per 2 schermpixels (of per LCD-pixel)
  var step = (w - padX * 2) / (cols - 1);

  function trace(values, minAmp) {
    ctx.beginPath();
    for (var i = 0; i < cols; i++) {
      var y = mid - Math.max(minAmp, values[i] * amp);
      if (i) ctx.lineTo(padX + i * step, y); else ctx.moveTo(padX, y);
    }
    for (var j = cols - 1; j >= 0; j--) ctx.lineTo(padX + j * step, mid + Math.max(minAmp, values[j] * amp));
    ctx.closePath();
  }

  var peaks = [], inner = [];
  for (var i = 0; i < cols; i++) {
    peaks.push(sampleAt(data, i, cols, 'max'));
    if (opts.inner) inner.push(Math.min(peaks[i], sampleAt(opts.inner, i, cols, 'mean')));
  }

  ctx.fillStyle = color;
  if (opts.inner) {
    ctx.globalAlpha = 0.3;                                // pieken: lichte laag
    trace(peaks, 0.5); ctx.fill();
    ctx.globalAlpha = 1;                                  // RMS: volle laag
    trace(inner, 0.5); ctx.fill();
  } else {
    trace(peaks, 0.5); ctx.fill();
  }

  // dun middenlijntje
  ctx.globalAlpha = 0.25;
  ctx.fillRect(padX, mid - 0.5, w - padX * 2, 1);
  ctx.globalAlpha = 1;

  if (opts.pixel) hardEdges(ctx, canvas.width, canvas.height);
}

// Maakt van halfdoorzichtige randpixels harde pixels in twee tinten (vol en licht), zoals een LCD.
function hardEdges(ctx, w, h) {
  var img = ctx.getImageData(0, 0, w, h), d = img.data;
  for (var i = 3; i < d.length; i += 4) d[i] = d[i] >= 170 ? 255 : d[i] >= 40 ? 80 : 0;
  ctx.putImageData(img, 0, 0);
}
