// Een nepgolfvorm voor de voorpagina, met een herkenbaar arrangement (intro, opbouw, drop, breakdown, drop, outro).

// Pseudo-willekeurig maar altijd hetzelfde, zodat de rustpagina niet bij elke refresh anders is
function hash(i) {
  var x = Math.sin(i * 12.9898 + 4.1414) * 43758.5453;
  return x - Math.floor(x);
}

// Een nepgolfvorm voor de voorpagina met een arrangement: intro, opbouw, drop, breakdown, drop, outro
export function idleWave(n) {
  var shape = [[0, .22], [.1, .28], [.2, .5], [.28, .95], [.48, .95], [.5, .3], [.66, .28], [.7, .95], [.9, .95], [1, .18]];
  var peaks = [], rms = [];
  for (var i = 0; i < n; i++) {
    var t = i / (n - 1), k = 1;
    while (k < shape.length - 1 && shape[k][0] < t) k++;
    var a = shape[k - 1], b = shape[k], u = (t - a[0]) / (b[0] - a[0]);
    var env = a[1] + (b[1] - a[1]) * (u * u * (3 - 2 * u));
    var beat = 0.8 + 0.2 * Math.abs(Math.sin(i * 0.95));
    var p = Math.min(1, env * (0.8 + 0.2 * hash(i)) * beat * 1.04);
    peaks.push(Math.max(0.03, p));
    rms.push(Math.max(0.02, p * (0.5 + 0.14 * hash(i + 777))));
  }
  return { peaks: peaks, rms: rms };
}
