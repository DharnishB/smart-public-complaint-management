// Shared helpers for both portals
window.PG = (() => {
  const $ = id => document.getElementById(id);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const STEPS = ['Submitted', 'Under Review', 'Assigned', 'In Progress', 'Resolved'];
  const STATUS_COLOR = { Submitted: 'var(--cy)', 'Under Review': 'var(--mut)', Assigned: 'var(--pu)', 'In Progress': 'var(--am)', Resolved: 'var(--gr)', Invalid: 'var(--rd)' };
  const PRIORITY_COLOR = { High: 'var(--rd)', Medium: 'var(--am)', Low: 'var(--gr)' };
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  // translations: window.I18N is sent with citizen pages (English / Tamil / Hindi); admin pages stay English
  const T = (key, vars = {}) => {
    let out = (window.I18N && window.I18N[key] !== undefined) ? window.I18N[key] : key;
    for (const k in vars) out = out.split('{' + k + '}').join(vars[k]);
    return out;
  };
  const tv = (prefix, value) => (window.I18N && window.I18N[prefix + value] !== undefined) ? window.I18N[prefix + value] : value;
  const pill = s => `<span class="pill" style="--c:${STATUS_COLOR[s]}">${esc(tv('status.', s))}</span>`;
  const bars = (rows, max, fv = v => v) => rows.map(([n, v, c]) =>
    `<li><span>${esc(n)}</span><span class="bar"><i style="width:${max ? v / max * 100 : 0}%;background:${c || 'var(--ac)'}"></i></span><b>${esc(fv(v))}</b></li>`).join('');

  // fetch wrapper: JSON in/out, sends you to login if the session expired
  async function api(url, opts = {}, loginUrl = '/') {
    const r = await fetch(url, { credentials: 'same-origin', ...opts });
    if (r.status === 401) { location.href = loginUrl; throw new Error('Please log in again.'); }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.error || 'Something went wrong. Please try again.');
    return data;
  }

  // simple #hash routing between the views of one page
  function router(views, onShow) {
    const show = () => {
      const v = (location.hash || '#' + views[0]).slice(1), name = views.includes(v) ? v : views[0];
      for (const n of views) {
        $('v-' + n).hidden = n !== name;
        if (n === name) $('n-' + n).setAttribute('aria-current', 'page'); else $('n-' + n).removeAttribute('aria-current');
      }
      onShow(name);
      return name;
    };
    addEventListener('hashchange', () => { show(); scrollTo(0, 0); });
    return show;
  }

  return { $, esc, T, tv, STEPS, STATUS_COLOR, PRIORITY_COLOR, MONTHS, pill, bars, api, router };
})();
