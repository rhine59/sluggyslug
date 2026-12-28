(async () => {
  const status = document.querySelector('#changes-status');
  const list = document.querySelector('#changes-list');
  const months = new Intl.DateTimeFormat('en-GB', {month:'long',year:'numeric',timeZone:'UTC'});
  const dates = new Intl.DateTimeFormat('en-GB', {dateStyle:'long',timeZone:'UTC'});
  fetch('/new/changes-subscribe', {cache:'no-store'})
    .then(response => response.ok ? response.json() : null)
    .then(config => {if (config?.ready) document.querySelector('#email-digest').hidden = false;})
    .catch(() => {});
  try {
    const response = await fetch('/new/search-data/changes.json', {cache:'no-cache'});
    if (!response.ok) throw new Error();
    const {baseline,updates} = await response.json();
    status.textContent = updates.length
      ? 'Tracking began ' + dates.format(new Date(baseline)) + '.'
      : 'Tracking began ' + dates.format(new Date(baseline)) + '. No changes have been detected yet.';
    let month, section;
    const anchors = new Set();
    for (const update of updates) {
      if (month !== update.date.slice(0,7)) {
        month = update.date.slice(0,7);
        section = document.createElement('section');
        const h = document.createElement('h2');
        h.textContent = months.format(new Date(update.date));
        section.append(h);
        list.append(section);
      }
      const details = document.createElement('details');
      if (!anchors.has(update.date)) {
        details.id = update.date;
        anchors.add(update.date);
      }
      const summary = document.createElement('summary');
      summary.textContent = dates.format(new Date(update.date)) + ' · ' + update.items.length + ' changes';
      const items = document.createElement('ul');
      for (const [action,url,title] of update.items) {
        const li = document.createElement('li');
        li.append(action + ' · ');
        if (action === 'Removed') li.append(title);
        else {
          const link = document.createElement('a');
          link.href = '/new/' + url;
          link.textContent = title;
          li.append(link);
        }
        items.append(li);
      }
      details.append(summary,items);
      section.append(details);
    }
    const anchor = document.getElementById(location.hash.slice(1));
    if (anchor instanceof HTMLDetailsElement) {
      anchor.open = true;
      anchor.scrollIntoView();
    }
  } catch {
    status.textContent = 'The change history is temporarily unavailable.';
  }
})();
