// Cross-domain preferences travel in links; no account or location data is shared.
const language = document.documentElement.lang;
const requested = new URLSearchParams(location.search).get('lang');
let preferred;
try { preferred = localStorage.getItem('rouleur.site-language'); } catch { /* Storage is optional. */ }
const target = ['fr', 'en', 'nl'].includes(requested) ? requested : location.pathname === '/' ? preferred : undefined;
if (['fr', 'en', 'nl'].includes(target) && target !== language) {
  const path = location.pathname.replace(/^\/(en|nl)(?=\/)/, '');
  location.replace((target === 'fr' ? '' : `/${target}`) + path + location.hash);
}
for (const link of document.querySelectorAll('[data-language]')) {
  link.addEventListener('click', () => {
    try { localStorage.setItem('rouleur.site-language', link.dataset.language); } catch { /* Navigation still works. */ }
  });
}
