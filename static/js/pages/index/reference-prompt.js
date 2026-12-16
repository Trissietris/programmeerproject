// Het optionele blok "eigen referenties": de tekst past zich aan het gekozen genre aan.
// Per genre staan data-name (leesbare naam) en data-own (true als de bezoeker al eigen referenties heeft) op de radio-knop.

export function setupReferencePrompt(genres) {
  const box = document.getElementById('opt-ref');
  const title = document.getElementById('opt-title');
  const desc = document.getElementById('opt-desc');
  const link = document.getElementById('opt-link');
  const calibrateUrl = link.dataset.base;

  function update() {
    const picked = genres.find((g) => g.checked);
    if (!picked) return;
    const name = picked.dataset.name;
    const own = picked.dataset.own === 'true';
    box.classList.toggle('active', own);
    link.href = calibrateUrl + '?genre=' + encodeURIComponent(picked.value);
    if (own) {
      title.textContent = 'Je gebruikt je eigen referenties voor ' + name;
      desc.textContent = 'Je track wordt vergeleken met de tracks die je eerder hebt ingesteld. Je kunt ze aanpassen of terugzetten naar de standaardwaarden.';
      link.textContent = 'Aanpassen';
    } else {
      title.textContent = 'Vergelijk met je eigen ' + name + '-referenties';
      desc.textContent = 'Standaard vergelijk ik je track met algemene richtwaarden voor ' + name + '. Liever vergelijken met tracks die jij goed vindt klinken? Upload ze één keer, ik onthoud ze voor al je volgende analyses.';
      link.textContent = 'Referenties instellen';
    }
  }
  return { update };
}
