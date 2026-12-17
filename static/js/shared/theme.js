// Nachtmodus: het knopje rechts in de kop.
// Het thema staat als data-theme="light" of "dark" op <html>; de kleuren zelf staan in static/css/base.css.
// Een klein script in base.html zet het thema al vóór het tekenen van de pagina, zodat er niets wit oplicht.
// De keuze onthouden we in localStorage. Zolang iemand niets gekozen heeft, volgen we de instelling van het systeem.
//
// Canvassen (golfvormen, grafieken, achtergrond) tekenen hun kleuren één keer. Daarom sturen we na een wissel
// het event 'themechange', zodat de pagina's alles opnieuw kunnen tekenen.

const KEY = 'mixhulp-theme';
const root = document.documentElement;
const button = document.getElementById('theme-toggle');
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');

function stored() {
  try { return localStorage.getItem(KEY); } catch (e) { return null; }   // kan uitstaan (bijv. privévenster)
}

function apply(theme) {
  root.dataset.theme = theme;
  if (button) {
    const dark = theme === 'dark';
    button.setAttribute('aria-pressed', dark);
    button.title = dark ? 'Nachtmodus uitzetten' : 'Nachtmodus aanzetten';
  }
  document.dispatchEvent(new CustomEvent('themechange', { detail: { theme } }));
}

if (button) {
  button.setAttribute('aria-pressed', root.dataset.theme === 'dark');
  button.addEventListener('click', () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem(KEY, next); } catch (e) { /* dan geldt het alleen voor deze pagina */ }
    apply(next);
  });
}

// Systeem wisselt (bijv. 's avonds automatisch donker) en de bezoeker heeft zelf nog niets gekozen
systemDark.addEventListener('change', (e) => {
  if (!stored()) apply(e.matches ? 'dark' : 'light');
});