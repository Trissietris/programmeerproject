// Tekent de grafieken van de tab "Grafieken en stats" op <canvas>-elementen. Geen externe libraries.
(function () {
  var MARGIN = { l: 46, r: 14, t: 12, b: 28 };

  function setup(canvas) {
    if (!canvas) return null;
    var dpr = window.devicePixelRatio || 1;
    var w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h) return null;                      // tab is verborgen
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.font = '12px ' + (getComputedStyle(document.body).fontFamily || 'sans-serif');
    return { ctx: ctx, w: w, h: h };
  }

  function fmtTime(s) {
    var m = Math.floor(s / 60), r = Math.round(s % 60);
    if (r === 60) { m += 1; r = 0; }
    return m + ':' + (r < 10 ? '0' : '') + r;
  }
  function fmtHz(f) { return f >= 1000 ? (f / 1000) + 'k' : String(f); }

  // Gemeenschappelijk assenstelsel. Geeft functies om data naar pixels te zetten.
  function axes(c, o) {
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

  function line(ctx, pts, color, fill, baseY) {
    ctx.beginPath();
    pts.forEach(function (p, i) { if (i) ctx.lineTo(p[0], p[1]); else ctx.moveTo(p[0], p[1]); });
    ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.lineJoin = 'round'; ctx.stroke();
    if (fill) {
      ctx.lineTo(pts[pts.length - 1][0], baseY); ctx.lineTo(pts[0][0], baseY); ctx.closePath();
      ctx.globalAlpha = 0.14; ctx.fillStyle = color; ctx.fill(); ctx.globalAlpha = 1;
    }
  }

  function timeAxis(duration) {
    var step = duration > 240 ? 60 : duration > 120 ? 30 : duration > 40 ? 15 : 5;
    var ticks = [];
    for (var t = 0; t <= duration; t += step) ticks.push(t);
    return { xmap: function (v) { return v / duration; }, xticks: ticks, xfmt: fmtTime };
  }

  // Loudness over de tijd (short-term LUFS)
  function loudness(canvas, d) {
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

  // Energie per frequentiegebied over de tijd
  function bandTime(canvas, d) {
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

  function spectrogram(canvas, d) {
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

  // Gemiddeld spectrum op een logaritmische frequentie-as
  function spectrum(canvas, d) {
    var c = setup(canvas); if (!c) return;
    var lmin = Math.log10(20), lmax = Math.log10(20000);
    var xt = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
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

  // Toonhoogteverdeling (chroma)
  function chroma(canvas, d) {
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

  // Stereo-vectorscoop: horizontaal zijsignaal, verticaal midden
  function scope(canvas, d) {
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

  window.drawCharts = function (d) {
    spectrogram(document.getElementById('c-spectro'), d);
    loudness(document.getElementById('c-loud'), d);
    bandTime(document.getElementById('c-bands'), d);
    spectrum(document.getElementById('c-spectrum'), d);
    chroma(document.getElementById('c-chroma'), d);
    scope(document.getElementById('c-scope'), d);
  };
})();