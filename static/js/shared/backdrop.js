// Achtergrond: een paar pixelige oscillatorgolven (sinus, blok, zaagtand) die langzaam voorbij schuiven,
// zoals op een oude oscilloscoop of een screensaver. We tekenen op lage resolutie, pixel voor pixel,
// en laten de browser het canvas blokkerig vergroten (image-rendering: pixelated in base.css).
// Stilstaand als iemand "minder beweging" heeft ingesteld.
import { cssColor } from './colors.js';

const canvas = document.getElementById('backdrop');
const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const PX = 3;   // een "pixel" is 3 schermpixels

// vorm van een golf op fase p, waarde -1..1
const SHAPES = {
  sine: (p) => Math.sin(p * Math.PI * 2),
  square: (p) => (((p % 1) + 1) % 1 < 0.5 ? 1 : -1),
  saw: (p) => 2 * (((p % 1) + 1) % 1) - 1,
};

// y: hoogte als deel van het scherm, amp en len in pixels, speed in pixels per seconde
const WAVES = [
  { shape: 'sine', y: 0.72, amp: 9, len: 110, speed: 4, color: '--navy', alpha: 0.13 },
  { shape: 'square', y: 0.83, amp: 4, len: 50, speed: -3, color: '--accent', alpha: 0.18 },
  { shape: 'saw', y: 0.92, amp: 3, len: 30, speed: 2, color: '--chart-dim', alpha: 0.22 },
];

function draw(t) {
  const w = Math.ceil(window.innerWidth / PX), h = Math.ceil(window.innerHeight / PX);
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, w, h);
  WAVES.forEach((wv) => {
    const f = SHAPES[wv.shape], mid = Math.round(h * wv.y), shift = (t / 1000) * wv.speed;
    ctx.globalAlpha = wv.alpha;
    ctx.fillStyle = cssColor(wv.color);
    let prev = null;
    for (let x = 0; x < w; x++) {
      const y = Math.round(mid - f((x + shift) / wv.len) * wv.amp);
      const top = prev === null ? y : Math.min(prev, y), bottom = prev === null ? y : Math.max(prev, y);
      ctx.fillRect(x, top, 1, bottom - top + 1);     // verticaal verbinden, zodat de lijn dicht blijft
      prev = y;
    }
  });
  ctx.globalAlpha = 1;
}

let last = 0;
function loop(t) {
  if (t - last > 120) { draw(t); last = t; }      // schokkerig mag: een paar beelden per seconde is genoeg
  requestAnimationFrame(loop);
}

if (canvas) {
  if (still) {
    draw(0);
    window.addEventListener('resize', () => draw(0));
    document.addEventListener('themechange', () => draw(0));   // nachtmodus aan/uit: nieuwe kleuren
  } else {
    requestAnimationFrame(loop);
  }
}