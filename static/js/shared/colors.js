// Kleuren uit de CSS-variabelen (static/css/base.css), zodat JavaScript en CSS dezelfde kleuren gebruiken.

export function cssColor(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}
