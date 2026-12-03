// Tag filter on the index page
(function () {
  const chips = document.querySelectorAll('.chip[data-filter]');
  if (!chips.length) return;
  const cards = document.querySelectorAll('.card');
  chips.forEach(c => c.addEventListener('click', () => {
    chips.forEach(x => x.classList.toggle('is-on', x === c));
    const f = c.dataset.filter;
    cards.forEach(card => { card.hidden = f !== '*' && !card.dataset.tags.split('|').includes(f); });
  }));
})();

// Slide viewer on project pages
(function () {
  const stage = document.querySelector('.stage');
  if (!stage) return;
  const imgs = [...stage.querySelectorAll('img')];
  const thumbs = [...document.querySelectorAll('.strip .t')];
  const cur = document.getElementById('cur');
  let i = 0;
  function go(n) {
    i = (n + imgs.length) % imgs.length;
    imgs.forEach((im, k) => im.classList.toggle('is-current', k === i));
    thumbs.forEach((t, k) => t.classList.toggle('is-current', k === i));
    if (cur) cur.textContent = i + 1;
    const t = thumbs[i]; if (t) t.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
    // preload neighbours
    [i + 1, i + 2].forEach(k => { const im = imgs[k % imgs.length]; if (im && im.loading === 'lazy') im.loading = 'eager'; });
  }
  stage.querySelector('.prev').addEventListener('click', e => { e.stopPropagation(); go(i - 1); });
  stage.querySelector('.next').addEventListener('click', e => { e.stopPropagation(); go(i + 1); });
  stage.addEventListener('click', e => { if (!e.target.closest('.nav')) go(i + 1); });
  thumbs.forEach(t => t.addEventListener('click', () => go(+t.dataset.i)));
  document.addEventListener('keydown', e => {
    if (e.target.closest('input, textarea')) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { go(i + 1); e.preventDefault(); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { go(i - 1); e.preventDefault(); }
  });
  // swipe
  let x0 = null;
  stage.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) go(dx < 0 ? i + 1 : i - 1);
  });
})();
