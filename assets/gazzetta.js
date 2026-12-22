// Frecce della tastiera per sfogliare, bottone per condividere. Il resto è HTML.
addEventListener('keydown', (ev) => {
  if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
  const rel = { ArrowLeft: 'prev', ArrowRight: 'next' }[ev.key];
  const a = rel && document.querySelector(`.barra [rel=${rel}]`);
  if (a) location.href = a.href;
});

const b = document.querySelector('[data-condividi]');
if (b && (navigator.share || navigator.clipboard)) {
  b.hidden = false;
  if (!navigator.share) b.textContent = 'Copia il link';
  b.addEventListener('click', async () => {
    const url = location.href.split('#')[0];
    try {
      if (navigator.share) await navigator.share({ title: document.title, url });
      else { await navigator.clipboard.writeText(url); b.textContent = 'Link copiato'; }
    } catch (err) { if (err.name !== 'AbortError') b.textContent = 'Copia il link dalla barra del browser'; }
  });
}
