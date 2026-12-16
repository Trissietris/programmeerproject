// Tekent alle grafieken van de tab "Grafieken en stats". Geen externe libraries, alles op <canvas>.
import { drawBandTime } from './band-time.js';
import { drawChroma } from './chroma.js';
import { drawLoudness } from './loudness.js';
import { drawScope } from './scope.js';
import { drawSpectrogram } from './spectrogram.js';
import { drawSpectrum } from './spectrum.js';

export function drawCharts(d) {
  drawSpectrogram(document.getElementById('c-spectro'), d);
  drawLoudness(document.getElementById('c-loud'), d);
  drawBandTime(document.getElementById('c-bands'), d);
  drawSpectrum(document.getElementById('c-spectrum'), d);
  drawChroma(document.getElementById('c-chroma'), d);
  drawScope(document.getElementById('c-scope'), d);
}
