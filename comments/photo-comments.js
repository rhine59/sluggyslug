(async () => {
  if (window !== window.top || document.querySelector('#slugs-comments')) return;
  const endpoint = '/new/photo-comments';
  try {
    const response = await fetch(endpoint + '?photo=%2Fnew%2Fassets%2Fclapdale.jpg');
    if (!response.ok || !response.headers.get('content-type')?.includes('application/json')) return;
  } catch { return; }
  const dialog = document.createElement('dialog');
  if (!dialog.showModal) return;
  dialog.id = 'slugs-comments';
  dialog.setAttribute('aria-label', 'Photo comments');
  dialog.style.cssText = 'width:min(32rem,90vw);max-height:85dvh;overflow:auto;border:1px solid #aaa;border-radius:8px;padding:1.25rem';
  dialog.innerHTML = '<button type="button" data-close>Close</button><h2>Photo comments</h2><img alt="" style="max-width:100%;max-height:24vh;object-fit:contain"><div data-list></div><button type="button" data-more hidden>More comments</button><form><p><label>Display name <input name="name" required maxlength="60"></label></p><p><label>Comment<br><textarea name="body" required maxlength="1500" rows="4" style="width:100%"></textarea></label></p><button type="submit">Post publicly</button></form><p role="status"></p>';
  document.body.append(dialog);
  const list = dialog.querySelector('[data-list]');
  const more = dialog.querySelector('[data-more]');
  const status = dialog.querySelector('[role=status]');
  const form = dialog.querySelector('form');
  const submit = form.querySelector('button');
  let photo, after, version = 0;
  function add(row) {
    const item = document.createElement('article');
    const name = document.createElement('strong');
    const body = document.createElement('p');
    name.textContent = row.name;
    body.textContent = row.body;
    body.style.cssText = 'white-space:pre-wrap;overflow-wrap:anywhere';
    item.append(name, body);
    list.append(item);
  }
  async function load() {
    const generation = version;
    more.disabled = true;
    try {
      const response = await fetch(endpoint + '?' + new URLSearchParams({photo, after}));
      if (!response.ok) throw Error();
      const rows = await response.json();
      if (generation !== version) return;
      rows.forEach(add);
      if (rows.length) after = rows.at(-1).id;
      more.hidden = rows.length < 50;
      status.textContent = list.children.length ? '' : 'No comments yet.';
    } catch {
      if (generation === version) status.textContent = 'Comments are currently unavailable.';
    } finally { more.disabled = false; }
  }
  more.onclick = load;
  dialog.querySelector('[data-close]').onclick = () => dialog.close();
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled) return;
    const generation = version;
    submit.disabled = true;
    try {
      const response = await fetch(endpoint, {method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({photo,...Object.fromEntries(new FormData(form))})});
      if (!response.ok) {
        if (response.status === 429 && generation === version) {
          status.textContent = 'Too many posts. Try again in a few minutes.';
          return;
        }
        throw Error();
      }
      const row = await response.json();
      if (generation !== version) return;
      form.elements.body.value = '';
      if (more.hidden && !more.disabled) {add(row); after = row.id;}
      status.textContent = 'Comment posted.';
    } catch {
      if (generation === version) status.textContent = 'Could not post. Your comment is still in the form.';
    } finally { submit.disabled = false; }
  });
  function localImage(value) {
    if (!value) return null;
    const url = new URL(value,location.href);
    return url.origin === location.origin && url.pathname.startsWith('/new/') &&
      /\.(jpe?g|png|gif|webp|avif|bmp|svg|tiff?)$/i.test(url.pathname) ? url.pathname : null;
  }
  function open(img) {
    const path = localImage(img.closest('a')?.href) || localImage(img.currentSrc || img.src);
    if (!path) return;
    photo = path;
    version++;
    after = 0;
    list.replaceChildren();
    more.hidden = true;
    status.textContent = 'Loading comments…';
    dialog.querySelector('img').src = photo;
    dialog.showModal();
    load();
  }
  const seen = new WeakSet();
  function decorate() {
    for (const img of document.images) {
      if (seen.has(img) || img.closest('#slugs-comments,#sun-reader') || !img.complete ||
          img.naturalWidth < 60 || img.naturalHeight < 50 || !localImage(img.currentSrc || img.src)) continue;
      const anchor = img.closest('a') || img;
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = 'Comments';
      button.style.cssText = 'font:12px system-ui;padding:3px 7px;margin:3px;cursor:pointer';
      button.onclick = () => open(img);
      anchor.after(button);
      seen.add(img);
    }
    const reader = document.querySelector('#sun-reader');
    if (reader && !reader.querySelector('[data-comments]')) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.comments = '';
      button.textContent = 'Comments';
      button.style.cssText = 'width:auto;border-radius:5px;padding:0 7px;font-size:12px';
      button.onclick = () => open(reader.querySelector('img'));
      reader.querySelector('.controls').append(button);
    }
  }
  decorate();
  document.addEventListener('load', event => {if(event.target instanceof HTMLImageElement) decorate();},true);
  const observer = new MutationObserver(records => {
    if (records.some(record => [...record.addedNodes].some(node => node.nodeType === 1 &&
      (node.matches('img,#sun-reader') || node.querySelector('img,#sun-reader'))))) decorate();
  });
  observer.observe(document.body,{childList:true,subtree:true});
})();
