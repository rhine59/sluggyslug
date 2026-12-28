(() => {
  const form = document.querySelector('#content-search');
  if (!form) return;
  const input = form.elements.q, category = form.elements.kind;
  const results = document.querySelector('#search-results');
  const status = document.querySelector('#search-status');
  const more = document.querySelector('#search-more');
  const normal = s => s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
  let rows, matches = [], shown = 0, timer, activeTerms = [];
  function append() {
    const batch = matches.slice(shown, shown + 40);
    for (const [url, title, kind, comments] of batch) {
      const article = document.createElement('article');
      article.className = 'entry';
      const info = document.createElement('div');
      const label = document.createElement('span');
      label.className = 'eyebrow';
      label.textContent = kind;
      const heading = document.createElement('h3');
      const link = document.createElement('a');
      link.href = '/new/' + url;
      link.textContent = title;
      const path = document.createElement('p');
      path.textContent = decodeURIComponent(url);
      path.style.overflowWrap = 'anywhere';
      heading.append(link);
      info.append(label, heading, path);
      const matched = activeTerms.length && comments.find(comment =>
        activeTerms.some(term => normal(comment).includes(term)));
      if (matched) {
        const excerpt = document.createElement('p');
        excerpt.textContent = 'Photo comment · ' + matched;
        excerpt.style.overflowWrap = 'anywhere';
        info.append(excerpt);
      }
      article.append(info);
      results.append(article);
    }
    shown += batch.length;
    more.hidden = shown >= matches.length;
    status.textContent = matches.length
      ? `Showing ${shown.toLocaleString()} of ${matches.length.toLocaleString()} results`
      : 'No matches. Try another search or choose All content.';
  }
  function search(update) {
    if (!rows) return;
    const query = input.value.trim();
    const terms = normal(query).split(/\s+/).filter(Boolean);
    activeTerms = terms;
    if (update) {
      const params = new URLSearchParams();
      if (query) params.set('q', query);
      if (category.value) params.set('kind', category.value);
      history.replaceState(null, '', location.pathname + (params.size ? '?' + params : ''));
    }
    matches = rows.filter(row => (!category.value || row[2] === category.value) &&
      terms.every(term => row[4].includes(term) || row[5].includes(term)));
    if (terms.length) {
      const rank = row => terms.filter(term => row[4].includes(term)).length;
      matches.sort((a,b) => rank(b) - rank(a));
    }
    shown = 0;
    results.replaceChildren();
    append();
  }
  const params = new URLSearchParams(location.search);
  input.value = params.get('q') || '';
  if ([...category.options].some(o => o.value === params.get('kind'))) category.value = params.get('kind');
  function trackSearch() {
    const term = input.value.trim().slice(0, 160);
    if (!term || !window.__slugsTraffic || !Array.isArray(window._paq)) return;
    window._paq.push(['trackSiteSearch', term, category.value || 'All content', matches.length]);
  }
  let submitted = false;
  form.addEventListener('submit', event => {
    event.preventDefault();
    clearTimeout(timer);
    if (!rows) {
      submitted = true;
      return;
    }
    search(true);
    trackSearch();
  });
  form.addEventListener('input', () => {clearTimeout(timer); timer = setTimeout(() => search(true), 120);});
  more.addEventListener('click', append);
  fetch('/new/search-data/archive-index.json', {cache:'no-cache'})
    .then(response => {if (!response.ok) throw Error(); return response.json();})
    .then(data => {
      rows = data.map(([url,title,kind,content,comments = []]) => [url,title,kind,comments,normal(title+' '+decodeURIComponent(url)),normal(content+' '+comments.join(' '))]);
      search(false);
      const referrer = document.referrer ? new URL(document.referrer) : null;
      const fromHome = referrer?.origin === location.origin &&
        ['/new/', '/new/index.html'].includes(referrer.pathname);
      if (submitted || fromHome) trackSearch();
    })
    .catch(() => {status.textContent = 'The search index could not load. Refresh this page to try again.';});
})();
