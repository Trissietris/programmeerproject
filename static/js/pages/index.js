// Voorpagina: verbindt de genrekeuze met de dropzone en het optionele referentieblok.
import { setupDropzone } from './index/dropzone.js';
import { setupReferencePrompt } from './index/reference-prompt.js';

const genres = Array.from(document.querySelectorAll('input[name="genre"]'));
const dropzone = setupDropzone(genres);
const referencePrompt = setupReferencePrompt(genres);

genres.forEach((g) => g.addEventListener('change', () => {
  dropzone.updateLock();
  referencePrompt.update();
}));
dropzone.updateLock();
referencePrompt.update();
