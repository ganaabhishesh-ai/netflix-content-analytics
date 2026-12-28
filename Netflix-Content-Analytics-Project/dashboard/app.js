(() => {
  const titles = Array.isArray(window.NETFLIX_TITLES) ? window.NETFLIX_TITLES : [];
  const byId = (id) => document.getElementById(id);
  const refs = {
    type: byId('typeFilter'), year: byId('yearFilter'), search: byId('searchFilter'),
    india: byId('indiaFilter'), total: byId('totalKpi'), movies: byId('moviesKpi'),
    shows: byId('showsKpi'), indian: byId('indiaKpi'), trend: byId('trendChart'),
    categories: byId('categoryChart'), table: byId('titleRows'), empty: byId('emptyState'),
    tableCount: byId('tableCount'), selection: byId('selectionLabel')
  };
  const number = new Intl.NumberFormat('en-IN');
  const esc = (value) => String(value).replace(/[&<>"']/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));

  if (!titles.length) {
    document.querySelector('main').innerHTML = '<section class="data-note"><div><strong>Dashboard data is missing.</strong><p>Run <code>python src/prepare_data.py</code> from the project folder to rebuild dashboard/data.js.</p></div></section>';
    return;
  }

  [...new Set(titles.map((item) => item.year).filter(Number.isFinite))].sort((a,b) => b-a).forEach((year) => {
    const option = document.createElement('option'); option.value = String(year); option.textContent = String(year); refs.year.append(option);
  });

  function filteredTitles() {
    const query = refs.search.value.trim().toLocaleLowerCase();
    return titles.filter((item) => (!refs.type.value || item.type === refs.type.value)
      && (!refs.year.value || item.year === Number(refs.year.value))
      && (!refs.india.checked || item.indian)
      && (!query || item.title.toLocaleLowerCase().includes(query)));
  }

  function renderTrend(rows) {
    const counts = new Map();
    rows.forEach((item) => { if (item.added) { const year = item.added.slice(0,4); counts.set(year, (counts.get(year) || 0) + 1); } });
    const entries = [...counts.entries()].sort((a,b) => a[0].localeCompare(b[0]));
    if (!entries.length) { refs.trend.innerHTML = '<div class="no-data">No dated records in this selection</div>'; return; }
    const width = 640, height = 230, left = 37, right = 12, top = 14, bottom = 32;
    const max = Math.max(...entries.map((entry) => entry[1]));
    const x = (index) => left + (entries.length === 1 ? (width-left-right)/2 : index * (width-left-right)/(entries.length-1));
    const y = (value) => height-bottom - (value/max)*(height-top-bottom);
    const points = entries.map((entry,index) => `${x(index)},${y(entry[1])}`).join(' ');
    const area = `${left},${height-bottom} ${points} ${x(entries.length-1)},${height-bottom}`;
    const grid = [0,.5,1].map((fraction) => {
      const lineY = top + fraction*(height-top-bottom);
      const label = Math.round(max*(1-fraction));
      return `<line class="grid-line" x1="${left}" y1="${lineY}" x2="${width-right}" y2="${lineY}"/><text class="axis-label" x="0" y="${lineY+3}">${number.format(label)}</text>`;
    }).join('');
    const labelIndices = new Set([0, Math.round((entries.length-1)*.25), Math.round((entries.length-1)*.5), Math.round((entries.length-1)*.75), entries.length-1]);
    const yearLabels = entries.map((entry,index) => labelIndices.has(index)
      ? `<text class="axis-label" text-anchor="middle" x="${x(index)}" y="${height-7}">${esc(entry[0])}</text>` : '').join('');
    const dots = entries.map((entry,index) => `<circle class="trend-point" cx="${x(index)}" cy="${y(entry[1])}" r="3.4"><title>${esc(entry[0])}: ${number.format(entry[1])} titles</title></circle>`).join('');
    refs.trend.innerHTML = `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Titles added by year"><defs><linearGradient id="areaGradient" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#e50914" stop-opacity=".27"/><stop offset="1" stop-color="#e50914" stop-opacity="0"/></linearGradient></defs>${grid}<polygon class="trend-area" points="${area}"/><polyline class="trend-line" points="${points}"/>${dots}${yearLabels}</svg>`;
  }

  function renderCategories(rows) {
    const counts = new Map();
    rows.forEach((item) => { if (item.category) counts.set(item.category, (counts.get(item.category) || 0) + 1); });
    const entries = [...counts.entries()].sort((a,b) => b[1]-a[1]).slice(0,6);
    if (!entries.length) { refs.categories.innerHTML = '<div class="no-data">No category values in this selection</div>'; return; }
    const max = entries[0][1];
    refs.categories.innerHTML = entries.map(([label,value]) => `<div class="category-row"><span class="category-name" title="${esc(label)}">${esc(label)}</span><span class="category-track"><span class="category-fill" style="display:block;width:${Math.max(2, value/max*100)}%"></span></span><span class="category-value">${number.format(value)}</span></div>`).join('');
  }

  function renderTable(rows) {
    const sorted = rows.slice().sort((a,b) => (b.year || 0)-(a.year || 0) || a.title.localeCompare(b.title)).slice(0,15);
    refs.table.innerHTML = sorted.map((item) => `<tr><td title="${esc(item.title)}">${esc(item.title)}</td><td>${item.year || '—'}</td><td><span class="type-pill">${esc(item.type)}</span></td><td>${esc(item.rating || 'Not listed')}</td><td>${esc(item.category || 'Not listed')}</td></tr>`).join('');
    refs.empty.hidden = rows.length > 0;
    refs.tableCount.textContent = rows.length ? `SHOWING ${sorted.length} OF ${number.format(rows.length)}` : '0 MATCHES';
  }

  function render() {
    const rows = filteredTitles();
    const movies = rows.filter((item) => item.type === 'Movie').length;
    const shows = rows.length - movies;
    const indian = rows.filter((item) => item.indian).length;
    refs.total.textContent = number.format(rows.length);
    refs.movies.textContent = number.format(movies);
    refs.shows.textContent = number.format(shows);
    refs.indian.textContent = `${number.format(indian)} · ${rows.length ? (indian*100/rows.length).toFixed(1) : '0.0'}%`;
    const hasFilters = Boolean(refs.type.value || refs.year.value || refs.search.value.trim() || refs.india.checked);
    refs.selection.textContent = refs.india.checked ? 'India-tagged records' : (hasFilters ? 'Filtered records' : 'All records');
    renderTrend(rows); renderCategories(rows); renderTable(rows);
  }

  [refs.type, refs.year, refs.search, refs.india].forEach((control) => control.addEventListener('input', render));
  byId('resetFilters').addEventListener('click', () => { refs.type.value=''; refs.year.value=''; refs.search.value=''; refs.india.checked=false; render(); });
  render();
})();
