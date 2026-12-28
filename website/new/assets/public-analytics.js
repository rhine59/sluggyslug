(async () => {
  const status = document.querySelector('#traffic-status');
  const countryNames = new Intl.DisplayNames(['en-GB'], {type: 'region'});
  const date = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
  function chart(id, rows, format = value => value) {
    const list = document.querySelector(id);
    const max = Math.max(1, ...rows.map(([,count]) => count));
    for (const [label, count, country] of rows) {
      const row = document.createElement('li');
      const name = document.createElement('span');
      const bar = document.createElement('meter');
      const number = document.createElement('strong');
      name.textContent = format(label, country);
      bar.max = max;
      bar.value = count;
      bar.setAttribute('aria-hidden', 'true');
      number.textContent = count.toLocaleString('en-GB');
      row.append(name, bar, number);
      list.append(row);
    }
    if (!rows.length) list.textContent = 'No visits recorded for this period.';
  }
  try {
    const response = await fetch('/new/analytics-data/traffic.json', {cache:'no-cache'});
    if (!response.ok) throw new Error('Report unavailable');
    const {through, daily, channels, countries, pages = [], towns = [], searches = 0, emptySearches = 0, popularSearches = []} = await response.json();
    const total = daily.reduce((sum, [,count]) => sum + count, 0);
    status.textContent = `${total.toLocaleString('en-GB')} recorded visits in the 30 days through ${date.format(new Date(through))}.`;
    document.querySelector('#search-traffic').textContent =
      `${searches.toLocaleString('en-GB')} submitted searches, including ${emptySearches.toLocaleString('en-GB')} with no results.`;
    if (popularSearches.length) chart('#popular-searches', popularSearches);
    else document.querySelector('#popular-searches').textContent = 'No popular terms to show yet.';
    chart('#daily-traffic', daily.slice().reverse(), value => date.format(new Date(value)));
    chart('#traffic-channels', channels);
    const countryLabel = code => /^[A-Z]{2}$/.test(code || '') ? countryNames.of(code) : code;
    chart('#traffic-countries', countries, countryLabel);
    chart('#traffic-towns', towns, (town, country) => country ? town + ', ' + countryLabel(country) : town);
    chart('#traffic-pages', pages, path => {
      try {return decodeURIComponent(path);} catch {return path;}
    });
  } catch {
    status.textContent = 'The traffic report is temporarily unavailable.';
  }
})();
