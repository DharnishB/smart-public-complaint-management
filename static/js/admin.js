// Officials' admin console: dashboard, priority queue, analytics
{
const { $, esc, STEPS, PRIORITY_COLOR: col, MONTHS, pill, bars } = PG;
const api = (url, opts) => PG.api(url, opts, '/admin/login');
const CAT_COLOR = { Roads: 'var(--cy)', Water: 'var(--pu)', Electricity: 'var(--pk)', Sanitation: 'var(--gr)', Others: 'var(--am)' };
let limit = 20, view = 'dashboard', stats = null;

/* ---------- dashboard ---------- */
async function renderDash() {
  try {
    stats = await api('/api/admin/stats');
    const s = stats;
    $('kpis').innerHTML = [[s.total, 'Total complaints', '--cy'], [s.resolved, 'Resolved', '--gr'], [s.pending, `Pending (${s.open_tickets} tickets)`, '--am'],
      [Math.round(s.resolved / s.total * 100) + '%', 'Resolution rate', '--pu'], [s.high_open, 'High priority open', '--rd']]
      .map(([v, l, c]) => `<div class="kpi" style="--c:var(${c})"><b>${esc(v)}</b><span>${esc(l)}</span></div>`).join('');
    $('extra').textContent = `${s.gps_pinned} complaint${s.gps_pinned === 1 ? '' : 's'} pinned by GPS · ${s.invalid} returned to citizens as invalid (photo did not match), not counted above.`;
    drawTrend(); drawDonut();
  } catch (e) { $('kpis').innerHTML = `<div class="err">${esc(e.message)}</div>`; }
  renderQueue();
}
async function renderQueue() {
  const p = new URLSearchParams({ q: $('q').value, category: $('fc').value, priority: $('fu').value, zone: $('fz').value, area: $('fa').value, status: $('fs').value, limit });
  try {
    const { total, items } = await api('/api/admin/complaints?' + p);
    $('qb').innerHTML = items.map(r => {
      const u = r.priority;
      return `<tr><td class="n" style="color:${col[u]}">${r.effective_score}</td>
        <td><b>${esc(r.id)}</b>${r.dup_group ? ` <span class="chip">${esc(r.dup_group)}</span>` : ''}<br>${esc(r.text)}${photoCell(r)}${r.voice_id ? `<br><a href="#" data-tr="${esc(r.id)}">ElevenLabs transcript</a><span class="note" data-trout="${esc(r.id)}"></span>` : ''}</td>
        <td>${esc(r.category)}</td><td>${r.street ? `<b>${esc(r.street)}</b><br>` : ''}${esc(r.area)} · ${esc(r.zone)}<br>${r.location_src === 'GPS' ? `<a href="${esc(r.map_url)}" target="_blank" rel="noopener">GPS pin · map</a>` : '<span class="note">Area only</span>'}</td><td class="n">${r.report_count}</td><td>${pill(r.status)}</td>
        <td>${r.status === 'Invalid' ? '<span class="od">Returned to citizen</span>' : r.status === 'Resolved' ? esc((r.resolved_at || '').slice(0, 10)) : r.hours_left > 0 ? r.hours_left + ' hrs left' : `<span class="od">Overdue +${r.wait_bonus}</span>`}</td>
        <td>${r.status === 'Resolved' || r.status === 'Invalid' ? '' : `<button data-adv="${esc(r.id)}">${STEPS[STEPS.indexOf(r.status) + 1]} →</button>`}</td></tr>`;
    }).join('') || `<tr><td colspan="8">No complaints match these filters.</td></tr>`;
    $('more').hidden = total <= limit;
    $('qn').textContent = `Showing ${Math.min(limit, total)} of ${total} tickets`;
  } catch (e) { $('qb').innerHTML = `<tr><td colspan="8" class="od">${esc(e.message)}</td></tr>`; }
}
function photoCell(r) {
  if (!r.photo_url) return '';
  const c = r.photo_check === 'relevant' ? ['good', 'AI verified'] : r.photo_check === 'irrelevant' ? ['bad', 'AI rejected'] : ['meh', 'Not checked'];
  return `<br><a href="${esc(r.photo_url)}" target="_blank" rel="noopener">View photo</a> <span class="chip ${c[0]}" title="${esc(r.photo_note || '')}">${c[1]}</span>`;
}
// choosing a zone narrows the area list to that zone
$('fz').addEventListener('input', () => {
  const z = $('fz').value;
  for (const o of $('fa').options) o.hidden = !!(o.value && z && o.dataset.zone !== z);
  if ($('fa').selectedOptions[0]?.hidden) $('fa').value = '';
});
$('qb').addEventListener('click', async e => {
  const tr = e.target.dataset?.tr;
  if (tr) {
    e.preventDefault();
    const out = document.querySelector(`[data-trout="${CSS.escape(tr)}"]`);
    out.textContent = ' Fetching from ElevenLabs…';
    try {
      const t = await api('/api/admin/transcript/' + encodeURIComponent(tr));
      out.innerHTML = `<br><b>Original (${esc(t.language || '?')}${t.seconds ? ', ' + t.seconds + ' s' : ''}):</b> “${esc(t.text)}”`;
    } catch (err) { out.textContent = ' ' + err.message; }
    return;
  }
  const id = e.target.dataset?.adv;
  if (!id) return;
  e.target.disabled = true;
  try { await api(`/api/admin/complaints/${encodeURIComponent(id)}/advance`, { method: 'POST' }); }
  catch (err) { $('qn').textContent = err.message; }
  renderDash();
});
['q', 'fc', 'fu', 'fz', 'fa', 'fs'].forEach(i => $(i).addEventListener('input', () => { limit = 20; renderQueue(); }));
$('more').addEventListener('click', () => { limit += 20; renderQueue(); });

/* ---------- charts ---------- */
const trend = $('trend');
function drawTrend() {
  if (!stats) return;
  const W = trend.clientWidth, H = trend.clientHeight;
  if (!W) return;
  const now = new Date(), cur = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
  const mm = stats.monthly.filter(([k]) => k < cur), part = stats.monthly.find(([k]) => k === cur);
  $('tnote').textContent = part ? `Complete months only. ${MONTHS[now.getMonth()]} so far: ${part[1]}.` : 'Complaints filed per month.';
  if (!mm.length) { trend.innerHTML = ''; return; }
  const max = Math.ceil(Math.max(...mm.map(m => m[1])) / 40) * 40 || 40, L = 34, R = 14, T = 10, B = 26, n = mm.length;
  const x = i => L + (n > 1 ? i * (W - L - R) / (n - 1) : (W - L - R) / 2), y = v => T + (1 - v / max) * (H - T - B);
  let g = '';
  for (let i = 0; i <= 4; i++) { const v = max * i / 4; g += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--soft)"/><text x="${L - 6}" y="${y(v) + 4}" fill="var(--mut)" font-size="11" text-anchor="end">${v}</text>`; }
  trend.innerHTML = g + `<polyline points="${mm.map(([, v], i) => `${x(i)},${y(v)}`).join(' ')}" fill="none" stroke="var(--ac)" stroke-width="3" stroke-linejoin="round"/>` +
    mm.map(([k, v], i) => `<circle cx="${x(i)}" cy="${y(v)}" r="4.5" fill="var(--ac)"><title>${MONTHS[+k.slice(5) - 1]} ${k.slice(0, 4)}: ${v}</title></circle><text x="${x(i)}" y="${H - 6}" fill="var(--mut)" font-size="11" text-anchor="middle">${MONTHS[+k.slice(5) - 1]}</text>`).join('');
}
new ResizeObserver(drawTrend).observe(trend);
function drawDonut() {
  const cc = stats.categories, tot = stats.total, R = 70, C = 2 * Math.PI * R;
  let off = 0;
  $('donut').innerHTML = `<g transform="rotate(-90 100 100)">` + cc.map(([c, v]) => {
    const len = v / tot * C, s = `<circle cx="100" cy="100" r="${R}" fill="none" stroke="${CAT_COLOR[c]}" stroke-width="34" stroke-dasharray="${len - 1.5} ${C - len + 1.5}" stroke-dashoffset="${-off}"><title>${esc(c)}: ${v}</title></circle>`;
    off += len; return s;
  }).join('') + `</g><text x="100" y="98" text-anchor="middle" fill="var(--ink)" font-size="28" font-weight="700">${tot}</text><text x="100" y="118" text-anchor="middle" fill="var(--mut)" font-size="12">complaints</text>`;
  $('cleg').innerHTML = cc.map(([c, v]) => `<li><i style="background:${CAT_COLOR[c]}"></i>${esc(c)}<b>${Math.round(v / tot * 100)}%</b></li>`).join('');
}

/* ---------- analytics ---------- */
const map = $('map');
function drawMap() {
  if (!stats) return;
  const W = map.clientWidth, H = map.clientHeight;
  if (!W) return;
  const la = [10.945, 11.09], lo = [76.89, 77.045], p = 14;
  const x = v => p + (v - lo[0]) / (lo[1] - lo[0]) * (W - 2 * p), y = v => H - p - (v - la[0]) / (la[1] - la[0]) * (H - 2 * p);
  map.innerHTML = `<rect width="${W}" height="${H}" fill="var(--pan2)" rx="8"/>` +
    Object.entries(stats.areas).map(([n, [, a, b]]) => `<circle cx="${x(b)}" cy="${y(a)}" r="${W < 520 ? 14 : 22}" fill="none" stroke="var(--soft)" stroke-dasharray="3 3"><title>${esc(n)}</title></circle>`).join('') +
    stats.map_resolved.map(([a, b]) => `<circle cx="${x(b)}" cy="${y(a)}" r="2" fill="var(--soft)"/>`).join('') +
    stats.map_open.filter(r => r.lat >= la[0] && r.lat <= la[1] && r.lon >= lo[0] && r.lon <= lo[1]).map(r => `<circle cx="${x(r.lon)}" cy="${y(r.lat)}" r="${4 + Math.min(r.count, 8) * 1.2}" fill="${col[r.priority]}" fill-opacity=".9" stroke="#fff" stroke-width="1.5"><title>${esc(r.id)} · ${esc(r.street ? r.street + ', ' : '')}${esc(r.area)}${r.gps ? ' (GPS)' : ''} · ${r.priority} (${r.score}) · ${r.count} report(s)\n${esc(r.text)}</title></circle>`).join('');
}
new ResizeObserver(drawMap).observe(map);
async function renderAnalytics() {
  try { stats = await api('/api/admin/stats'); } catch (e) { $('hot').innerHTML = `<li class="od">${esc(e.message)}</li>`; return; }
  const s = stats;
  $('hot').innerHTML = bars(s.areas_open.map(([a, v]) => [a, v, 'var(--rd)']), s.areas_open[0]?.[1] || 1);
  const fx = ['High', 'Medium', 'Low'].map(u => [u, s.fix_hours[u], col[u]]);
  $('fix').innerHTML = bars(fx, Math.max(...fx.map(f => f[1])), v => v + 'h');
  $('modes').innerHTML = bars(s.modes.map(([k, v]) => [k, v, 'var(--pu)']), s.modes[0][1]);
  $('langs').innerHTML = bars(s.languages.map(([k, v]) => [k, v, 'var(--cy)']), s.languages[0][1]);
  drawMap();
}

/* ---------- routing + auto refresh ---------- */
const show = PG.router(['dashboard', 'analytics'], name => { view = name; name === 'dashboard' ? renderDash() : renderAnalytics(); });
setInterval(() => {
  if (document.hidden || document.activeElement?.matches('input,select')) return;
  view === 'dashboard' ? renderDash() : renderAnalytics();
}, 15000);
show();
}
