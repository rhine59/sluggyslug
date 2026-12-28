(async () => {
  const status = document.querySelector('#traffic-status');
  const countryNames = new Intl.DisplayNames(['en-GB'], {type: 'region'});
  const date = new Intl.DateTimeFormat('en-GB', {day: 'numeric', month: 'short', timeZone: 'UTC'});
  function chart(id, rows, format = value => value) {
    const list = document.querySelector(id);
    const max = Math.max(1, ...rows.map(([,count]) => count));
    for (const [label, count] of rows) {
      const row = document.createElement('li');
      const name = document.createElement('span');
      const bar = document.createElement('meter');
      const number = document.createElement('strong');
      name.textContent = format(label);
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
    const {through, daily, channels, countries} = await response.json();
    const total = daily.reduce((sum, [,count]) => sum + count, 0);
    status.textContent = `${total.toLocaleString('en-GB')} recorded visits in the 30 days through ${date.format(new Date(through))}.`;
    chart('#daily-traffic', daily.slice().reverse(), value => date.format(new Date(value)));
    chart('#traffic-channels', channels);
    chart('#traffic-countries', countries, value => /^[A-Z]{2}$/.test(value) ? countryNames.of(value) : value);
  } catch {
    status.textContent = 'The traffic report is temporarily unavailable.';
  }
})();
