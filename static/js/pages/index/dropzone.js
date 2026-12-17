// De dropzone op de voorpagina: golfvorm tekenen, uploaden pas na een genrekeuze, slepen en versturen.
import { cssColor } from '../../shared/colors.js';
import { drawWave } from '../../wave/draw-wave.js';
import { idleWave } from '../../wave/idle-wave.js';

export function setupDropzone(genres) {
  const canvas = document.getElementById('wave');
  const drop = document.getElementById('drop');
  const input = document.getElementById('file');
  const upload = document.getElementById('upload');
  const hint = document.getElementById('hint');

  const idle = idleWave(600);
  const render = () => drawWave(canvas, idle.peaks, cssColor('--wave'), { inner: idle.rms, pixel: 2 });
  window.addEventListener('resize', render);
  document.addEventListener('themechange', render);   // nachtmodus aan/uit: golfvorm in de nieuwe kleur
  render();

  const genreChosen = () => genres.some((g) => g.checked);

  // Uploaden kan pas na het kiezen van een genre
  function updateLock() {
    const open = genreChosen();
    upload.classList.toggle('locked', !open);
    input.disabled = !open;
    hint.textContent = open ? 'WAV, MP3, FLAC of OGG · max. 70 MB' : 'Kies eerst een genre hierboven';
  }

  function send() {
    if (!genreChosen() || !input.files.length) return;
    document.getElementById('name').textContent = input.files[0].name;
    document.getElementById('loading').hidden = false;
    document.getElementById('form').submit();
  }

  input.addEventListener('change', send);
  ['dragenter', 'dragover'].forEach((e) => {
    drop.addEventListener(e, (ev) => {
      ev.preventDefault();
      if (genreChosen()) drop.classList.add('over');
    });
  });
  ['dragleave', 'drop'].forEach((e) => {
    drop.addEventListener(e, (ev) => { ev.preventDefault(); drop.classList.remove('over'); });
  });
  drop.addEventListener('drop', (ev) => {
    if (!genreChosen()) return;
    input.files = ev.dataTransfer.files;
    send();
  });

  return { updateLock };
}