// Tekent een golfvorm van staafjes op een <canvas>.
function idlePeaks(n) {
  var out = [];
  for (var i = 0; i < n; i++) {
    var t = i / n;
    var env = Math.sin(t * Math.PI) * 0.55 + 0.15;
    var wob = (Math.sin(i * 1.7) + Math.sin(i * 0.63 + 1) + Math.sin(i * 0.21)) / 6 + 0.5;
    out.push(Math.max(0.04, env * wob * 1.4));
  }
  return out;
}

function cssColor(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

function drawWave(canvas, data, color) {
  var ctx = canvas.getContext('2d');
  var dpr = window.devicePixelRatio || 1;
  var w = canvas.clientWidth, h = canvas.clientHeight;
  canvas.width = w * dpr;
  canvas.height = h * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  var barW = 3, gap = 4, n = Math.floor((w - 40) / (barW + gap));
  var x0 = (w - n * (barW + gap) + gap) / 2;
  ctx.fillStyle = color;
  for (var i = 0; i < n; i++) {
    var p = data[Math.floor(i / n * data.length)];
    var bh = Math.max(4, p * (h - 24));
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x0 + i * (barW + gap), (h - bh) / 2, barW, bh, 1.5);
    else ctx.rect(x0 + i * (barW + gap), (h - bh) / 2, barW, bh);
    ctx.fill();
  }
}
