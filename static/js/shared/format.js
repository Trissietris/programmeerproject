// Getallen leesbaar maken voor de assen van de grafieken.

export function fmtTime(s) {
  var m = Math.floor(s / 60), r = Math.round(s % 60);
  if (r === 60) { m += 1; r = 0; }
  return m + ':' + (r < 10 ? '0' : '') + r;
}
export function fmtHz(f) { return f >= 1000 ? (f / 1000) + 'k' : String(f); }
