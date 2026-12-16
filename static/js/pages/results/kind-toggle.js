// Mix of master: toon alleen het oordeel en de bevindingen van de gekozen variant.

export function setupKindToggle(detected) {
  const buttons = document.querySelectorAll('.seg-btn');

  function showKind(kind) {
    buttons.forEach((b) => {
      const on = b.dataset.kind === kind;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', on);
    });
    document.querySelectorAll('[data-kind].verdict, ul.tips[data-kind]').forEach((el) => {
      el.hidden = el.dataset.kind !== kind;
    });
  }

  buttons.forEach((b) => b.addEventListener('click', () => showKind(b.dataset.kind)));
  showKind(detected);
}
