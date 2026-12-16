// De tabs Feedback en Grafieken en stats. Na elke wissel tekenen we alles opnieuw,
// want een verborgen canvas heeft geen breedte.

export function setupTabs(render) {
  const tabs = document.querySelectorAll('.tab');

  function showTab(name) {
    tabs.forEach((t) => {
      const on = t.dataset.tab === name;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', on);
      document.getElementById('tab-' + t.dataset.tab).hidden = !on;
    });
    render();
    if (history.replaceState) history.replaceState(null, '', name === 'charts' ? '#grafieken' : location.pathname);
  }

  tabs.forEach((t) => t.addEventListener('click', () => showTab(t.dataset.tab)));
  window.addEventListener('resize', render);
  showTab(location.hash === '#grafieken' ? 'charts' : 'feedback');
}
