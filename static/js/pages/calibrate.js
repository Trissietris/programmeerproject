// Referenties instellen: laat zien hoeveel bestanden gekozen zijn en toont een wachtmelding bij het versturen.

const input = document.getElementById('files');
const label = document.getElementById('files-label');

input.addEventListener('change', () => {
  const n = input.files.length;
  label.textContent = n ? n + (n === 1 ? ' bestand gekozen' : ' bestanden gekozen') : 'Kies meerdere bestanden';
});

document.getElementById('form').addEventListener('submit', () => {
  document.getElementById('go').disabled = true;
  document.getElementById('loading').hidden = false;
});
