(() => {
  const gallery = document.querySelector('.sun-gallery');
  const pages = [...document.querySelectorAll('.sun-photo > a:first-child')];
  const viewer = document.createElement('dialog');
  if (!gallery || !pages.length || !viewer.showModal) return;
  viewer.id = 'sun-reader';
  viewer.setAttribute('aria-label', document.querySelector('h1').textContent);
  viewer.innerHTML = `
    <div class="scan"><img alt=""></div>
    <div class="controls">
      <button type="button" aria-label="Previous page">←</button>
      <span aria-live="polite"></span>
      <button type="button" aria-label="Next page">→</button>
      <a target="_blank" rel="noopener">Full size</a>
      <button type="button" autofocus aria-label="Close viewer">×</button>
    </div>`;
  document.body.append(viewer);
  const image = viewer.querySelector('img');
  const [prev, next, close] = viewer.querySelectorAll('button');
  let current = 0;
  function show(index) {
    current = (index + pages.length) % pages.length;
    const page = pages[current];
    image.alt = page.querySelector('img').alt;
    image.src = viewer.querySelector('a').href = page.href;
    viewer.querySelector('span').textContent = (current + 1) + ' / ' + pages.length;
  }
  gallery.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const index = pages.findIndex(page => page.href === link.href);
    if (index < 0) return;
    event.preventDefault();
    show(index);
    viewer.showModal();
  });
  prev.onclick = () => show(current - 1);
  next.onclick = () => show(current + 1);
  close.onclick = () => viewer.close();
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') prev.click();
    if (event.key === 'ArrowRight') next.click();
  });
  const scan = viewer.querySelector('.scan');
  let start;
  scan.addEventListener('touchstart', event => {
    start = event.touches.length === 1 && (window.visualViewport?.scale ?? 1) <= 1.01
      ? event.touches[0] : null;
  }, {passive:true});
  scan.addEventListener('touchcancel', () => { start = null; });
  scan.addEventListener('touchend', event => {
    if (!start) return;
    const end = event.changedTouches[0];
    const dx = end.clientX - start.clientX;
    const dy = end.clientY - start.clientY;
    start = null;
    if (Math.abs(dx) >= 40 && Math.abs(dx) > Math.abs(dy) * 1.4)
      show(current + (dx < 0 ? 1 : -1));
  });
})();
