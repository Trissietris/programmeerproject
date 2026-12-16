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
  drawWave(waveCanvas, data.peaks, cssColor('--accent'), { inner: data.waveRms });
  drawWave(curveCanvas, data.curve, cssColor('--accent'), { inner: data.curve.map((v) => v * 0.55) });
  drawCharts(data.charts);
}

setupKindToggle(data.detected);
setupTabs(render);
