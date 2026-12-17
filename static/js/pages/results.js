// Resultatenpagina: golfvorm, grafieken, tabs en de keuze tussen mix en master.
// De gegevens komen van de server in <script type="application/json" id="page-data">.
import { drawCharts } from '../charts/index.js';
import { cssColor } from '../shared/colors.js';
import { drawWave } from '../wave/draw-wave.js';
import { setupKindToggle } from './results/kind-toggle.js';
import { setupTabs } from './results/tabs.js';

const data = JSON.parse(document.getElementById('page-data').textContent);
const waveCanvas = document.getElementById('wave');
const curveCanvas = document.getElementById('curve');

function render() {
  drawWave(waveCanvas, data.peaks, cssColor('--lcd-ink'), { inner: data.waveRms });
  drawWave(curveCanvas, data.curve, cssColor('--lcd-ink'), { inner: data.curve.map((v) => v * 0.55), pixel: 2 });
  drawCharts(data.charts);
}

setupKindToggle(data.detected);
setupTabs(render);
document.addEventListener('themechange', render);      // nachtmodus aan/uit: grafieken in de nieuwe kleuren
if (document.fonts) document.fonts.ready.then(render);   // opnieuw tekenen zodra de lettertypes er zijn