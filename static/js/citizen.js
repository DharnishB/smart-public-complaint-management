// Citizen portal: file a complaint, see my complaints, track one.
// Every message uses T('key') so it appears in the chosen language (English / Tamil / Hindi, see i18n.py).
{
const { $, esc, T, tv, STEPS, STATUS_COLOR, PRIORITY_COLOR: col, pill } = PG;
const api = (url, opts) => PG.api(url, opts, '/citizen/login');
const prio = p => tv('prio.', p);                 // High / Medium / Low in the chosen language
const zoneName = z => tv('zone.', z);
let mode = 'Text', timer = null, reqNo = 0, view = 'file', pin = null, voiceId = null;

/* ---------- location: street + area (zone automatic) + optional GPS pin ---------- */
const areaOpt = () => $('area').selectedOptions[0];
function showZone() {
  $('zonenote').innerHTML = esc(T('zone_note', { zone: zoneName(areaOpt().dataset.zone) }));
}
$('area').addEventListener('change', showZone);

function distM(a, b, c, d) {  // metres between two GPS points
  const r = x => x * Math.PI / 180, dp = r(c - a), dl = r(d - b);
  const h = Math.sin(dp / 2) ** 2 + Math.cos(r(a)) * Math.cos(r(c)) * Math.sin(dl / 2) ** 2;
  return 6371000 * 2 * Math.asin(Math.sqrt(h));
}
function pickNearestArea() {
  let best = null, bd = Infinity;
  for (const o of $('area').options) { const d = distM(pin.lat, pin.lon, +o.dataset.lat, +o.dataset.lon); if (d < bd) { bd = d; best = o; } }
  const acc = pin.acc ? ` (±${Math.round(pin.acc)} m)` : '';
  if (bd <= 5000) {
    $('area').value = best.value; showZone();
    $('gpsnote').innerHTML = `<span class="ok">${esc(T('gps_pinned', { acc, area: best.value, zone: zoneName(best.dataset.zone) }))}</span>`;
  } else {
    $('gpsnote').innerHTML = `<span class="warn">${esc(T('gps_far', { acc, km: (bd / 1000).toFixed(1) }))}</span>`;
  }
  schedule();
}

let leaflet = null, map = null, marker = null;
function loadLeaflet() {
  if (window.L) return Promise.resolve(window.L);
  if (leaflet) return leaflet;
  leaflet = new Promise((ok, fail) => {
    const s = document.createElement('script');
    s.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'; s.crossOrigin = '';
    s.onload = () => ok(window.L); s.onerror = () => { leaflet = null; fail(new Error('map offline')); };
    document.head.appendChild(s);
  });
  return leaflet;
}
async function showMap() {
  $('gpsmap').hidden = false;
  try {
    const L = await loadLeaflet();
    if (!map) {
      map = L.map('gpsmap');
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap contributors' }).addTo(map);
      marker = L.marker([pin.lat, pin.lon], { draggable: true }).addTo(map);
      const move = ll => { pin = { lat: ll.lat, lon: ll.lng, acc: null }; marker.setLatLng(ll); pickNearestArea(); };
      marker.on('dragend', () => move(marker.getLatLng()));
      map.on('click', e => move(e.latlng));
    }
    marker.setLatLng([pin.lat, pin.lon]);
    map.setView([pin.lat, pin.lon], 17);
    setTimeout(() => map.invalidateSize(), 50);
  } catch (e) {
    $('gpsmap').hidden = true;  // no internet for map tiles: the pin is still saved
    $('gpsnote').innerHTML += ` <span class="note">${esc(T('gps_offline', { lat: pin.lat.toFixed(5), lon: pin.lon.toFixed(5) }))}</span>`;
  }
}
$('gpsbtn').addEventListener('click', () => {
  if (!navigator.geolocation) { $('gpsnote').textContent = T('gps_no_browser'); return; }
  if (!window.isSecureContext) { $('gpsnote').textContent = T('gps_insecure'); return; }
  $('gpsnote').textContent = T('gps_finding');
  navigator.geolocation.getCurrentPosition(p => {
    pin = { lat: p.coords.latitude, lon: p.coords.longitude, acc: p.coords.accuracy };
    $('gpsclear').hidden = false; $('gpsbtn').textContent = T('gps_update');
    pickNearestArea(); showMap();
  }, err => {
    $('gpsnote').textContent = err.code === 1 ? T('gps_denied') : err.code === 3 ? T('gps_timeout') : T('gps_unavail');
  }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 });
});
function clearPin() {
  pin = null; $('gpsmap').hidden = true; $('gpsclear').hidden = true; $('gpsbtn').textContent = T('gps_btn');
  $('gpsnote').textContent = T('gps_skip'); schedule();
}
$('gpsclear').addEventListener('click', clearPin);

/* ---------- live AI verdict while typing ---------- */
function emptySlip() {
  const s = $('slip');
  s.style.removeProperty('--c');
  s.innerHTML = `<div class="vh"><b>${esc(T('v_title'))}</b><span class="note">${esc(T('v_wait'))}</span></div>
    <div class="ring" style="--p:0"><span>–</span></div><p class="empty">${esc(T('v_start'))}</p>`;
}
function renderSlip(v) {
  const s = $('slip'), place = $('place').value, area = $('area').value;
  s.style.setProperty('--c', col[v.priority]);
  const li = (n, val, max) => `<li><span>${esc(n)}</span><span class="bar"><i style="width:${val / max * 100}%"></i></span><b>+${val}</b></li>`;
  const near = place === 'None' ? T('near_nothing') : T('near_x', { place: tv('place.', place) });
  s.innerHTML = `<div class="vh"><b>${esc(T('v_title'))}</b></div>
    <div class="ring" style="--p:${v.total}"><span>${v.total}<small>/ 100</small></span></div>
    <span class="prio">${esc(prio(v.priority))}</span>
    <p class="act">${esc(tv('action.', v.priority))} · ${esc(T('within_hrs', { h: v.sla_hours }))}</p>
    <dl><dt>${esc(T('category'))}</dt><dd>${esc(tv('cat.', v.category))}</dd><dt>${esc(T('sent_to'))}</dt><dd>${esc(tv('dept.', v.department))}</dd>
    <dt>${esc(T('language'))}</dt><dd>${esc(tv('lang.', v.lang))}</dd>
    <dt>${esc(T('signal'))}</dt><dd>${v.why.length ? v.why.map(w => `<span class="chip">${esc(w)}</span>`).join(' ') : esc(T('none_found'))}</dd></dl>
    <ul class="bd">${li(T('what_says'), v.text_score, 84)}${li(near, v.place_bonus, 8)}${li(T('other_reports'), v.report_bonus, 10)}</ul>
    ${v.duplicate ? `<div class="dup">${esc(T('dup', { id: v.duplicate.id, where: pin ? T('dup_pin') : T('dup_area', { area }), n: v.duplicate.count }))}<br><span class="note">“${esc(v.duplicate.text)}”</span></div>` : ''}`;
}
async function refreshSlip() {
  const text = $('txt').value.trim();
  if (!text) { emptySlip(); return; }
  const n = ++reqNo, body = { text, area: $('area').value, place: $('place').value };
  if (pin) Object.assign(body, { lat: pin.lat, lon: pin.lon, accuracy: pin.acc });
  try {
    const v = await api('/api/analyse', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (n === reqNo) renderSlip(v);
  } catch (e) { if (n === reqNo) $('slip').innerHTML = `<p class="note">${esc(e.message)}</p>`; }
}
const schedule = () => { clearTimeout(timer); timer = setTimeout(refreshSlip, 300); };
['txt', 'place', 'area'].forEach(i => $(i).addEventListener('input', schedule));
document.querySelectorAll('.ex').forEach(b => b.addEventListener('click', () => {
  $('txt').value = b.textContent;
  if (b.dataset.place) $('place').value = b.dataset.place;
  refreshSlip();
}));
$('photo').addEventListener('change', e => {
  const f = e.target.files[0];
  if (!f) { $('pv').hidden = true; $('photo').closest('.drop').querySelector('.drop-text').textContent = T('add_photo'); return; }
  $('pv').src = URL.createObjectURL(f); $('pv').hidden = false;
  $('photo').closest('.drop').querySelector('.drop-text').textContent = T('change_photo');
  if (mode === 'Text') mode = 'Photo';
});

/* ---------- voice input: ElevenLabs Scribe (recorded here, transcribed on the server) ---------- */
const useEleven = $('mic').dataset.stt === 'elevenlabs';
const addText = t => { $('txt').value = ($('txt').value + ' ' + t).trim(); mode = 'Voice'; refreshSlip(); };
let recorder = null, chunks = [], stopTimer = null;

async function startRecording() {
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) { $('micnote').textContent = T('rec_unsupported'); return; }
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
  catch (e) { $('micnote').textContent = T('mic_denied'); return; }
  const type = ['audio/webm;codecs=opus', 'audio/webm', 'audio/ogg', 'audio/mp4'].find(t => MediaRecorder.isTypeSupported(t)) || '';
  recorder = new MediaRecorder(stream, type ? { mimeType: type } : {});
  chunks = [];
  recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
  recorder.onstop = async () => {
    clearTimeout(stopTimer); stream.getTracks().forEach(t => t.stop());
    $('mic').classList.remove('rec'); $('mic').textContent = T('speak'); $('mic').disabled = true;
    const blob = new Blob(chunks, { type: recorder.mimeType || 'audio/webm' });
    recorder = null;
    const ext = blob.type.includes('ogg') ? 'ogg' : blob.type.includes('mp4') ? 'm4a' : 'webm';
    const fd = new FormData();
    fd.append('audio', blob, 'voice.' + ext); fd.append('lang', $('vlang').value);
    $('micnote').textContent = T('transcribing');
    try {
      const r = await api('/api/transcribe', { method: 'POST', body: fd });
      addText(r.text); if (r.transcription_id) voiceId = r.transcription_id;
      const conf = r.confidence ? T('conf_sure', { p: Math.round(r.confidence * 100) }) : '';
      $('micnote').textContent = T('detected', { lang: r.language ? tv('lang.', r.language) : T('unknown'), conf });
    } catch (err) { $('micnote').textContent = err.message; }
    finally { $('mic').disabled = false; }
  };
  recorder.start();
  $('mic').classList.add('rec'); $('mic').textContent = T('stop'); $('micnote').textContent = T('recording');
  stopTimer = setTimeout(() => recorder && recorder.state === 'recording' && recorder.stop(), 60000);
}

// fallback when no ElevenLabs key: the browser's own speech recognition (Chrome / Edge)
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let rec = null;
function browserSpeech() {
  if (!SR) { $('micnote').textContent = T('voice_needs'); return; }
  if (rec) { rec.stop(); return; }
  try {
    rec = new SR(); rec.lang = { en: 'en-IN', hi: 'hi-IN' }[$('vlang').value] || 'ta-IN'; rec.interimResults = false;
    rec.onresult = e => addText([...e.results].map(r => r[0].transcript).join(' '));
    rec.onerror = e => { $('micnote').textContent = e.error === 'not-allowed' ? T('mic_denied') : T('voice_error', { e: e.error }); };
    rec.onend = () => { rec = null; $('mic').classList.remove('rec'); $('mic').textContent = T('speak'); };
    rec.start(); $('mic').classList.add('rec'); $('mic').textContent = T('stop'); $('micnote').textContent = T('listening');
  } catch (err) { rec = null; $('micnote').textContent = T('voice_na'); }
}

$('mic').addEventListener('click', () => {
  if (!useEleven) return browserSpeech();
  if (recorder && recorder.state === 'recording') recorder.stop(); else startRecording();
});

/* ---------- photo notes from the server (stored in English) shown in the chosen language ---------- */
function localNote(note) {
  if (!note) return '';
  const saw = note.split('AI saw:')[1];
  if (note.startsWith('Photo does not show')) return T('note_mismatch') + (saw ? ' ' + T('note_saw', { x: saw.trim() }) : '');
  if (note.startsWith('AI saw:')) return T('note_saw', { x: saw.trim() });
  if (note.startsWith('Photo matches')) return T('photo_ok');
  if (note.startsWith('Photo AI is busy')) return T('note_busy');
  if (note.startsWith('Photo AI is off')) return T('note_off');
  if (note.startsWith('Photo AI')) return T('note_err');
  return note;
}

/* ---------- submit ---------- */
function photoLine(r) {
  if (!r.photo_check) return '';
  if (r.photo_check === 'relevant') return `<br><span class="ok">${esc(T('photo_ok'))}</span> ${esc(localNote(r.photo_note))}`;
  return `<br><span class="warn">${esc(T('photo_unchecked'))}</span> ${esc(localNote(r.photo_note))}`;
}
$('f').addEventListener('submit', async e => {
  e.preventDefault();
  const text = $('txt').value.trim();
  if (!text) { $('txt').focus(); return; }
  const fd = new FormData();
  fd.append('text', text); fd.append('street', $('street').value.trim()); fd.append('area', $('area').value);
  fd.append('place', $('place').value); fd.append('mode', mode);
  if (voiceId && mode === 'Voice') fd.append('voice_id', voiceId);
  if (pin) { fd.append('lat', pin.lat); fd.append('lon', pin.lon); if (pin.acc) fd.append('accuracy', pin.acc); }
  const file = $('photo').files[0];
  if (file) fd.append('photo', file);
  const btn = $('f').querySelector('button[type=submit]');
  btn.disabled = true; btn.textContent = file ? T('checking_photo') : T('submitting');
  try {
    const r = await api('/api/complaints', { method: 'POST', body: fd });
    if (r.status === 'Invalid') {
      $('done').innerHTML = `<div class="err">${esc(T('returned_msg', { id: r.id }))}<br>${esc(localNote(r.reason))}<br><a href="#track" id="golink">${esc(T('fix_link'))}</a></div>`;
    } else {
      $('done').innerHTML = `<div class="msg">${esc(T('ok_registered', { id: r.id, prio: prio(r.priority), dept: tv('dept.', r.department) }))}${r.merged_with ? ' ' + esc(T('merged', { id: r.merged_with, n: r.report_count })) : ''}${photoLine(r)} <a href="#track" id="golink">${esc(T('track_it'))}</a></div>`;
      $('txt').value = ''; $('street').value = ''; mode = 'Text'; voiceId = null; $('pv').hidden = true; $('photo').value = ''; $('photo').closest('.drop').querySelector('.drop-text').textContent = T('add_photo'); clearPin(); emptySlip();
    }
    $('golink').addEventListener('click', () => { $('tid').value = r.id; });
  } catch (err) {
    $('done').innerHTML = `<div class="err">${esc(err.message)}</div>`;
  } finally { btn.disabled = false; btn.textContent = T('submit'); }
});

/* ---------- my complaints ---------- */
async function renderMine() {
  try {
    const rows = await api('/api/my-complaints');
    $('mylist').innerHTML = rows.length ? rows.map(r => `<li data-id="${esc(r.id)}" style="--c:${STATUS_COLOR[r.status]}"><span><b>${esc(r.text.length > 60 ? r.text.slice(0, 58) + '…' : r.text)}</b></span>${pill(r.status)}
      <small>${esc(r.id)} · ${esc(r.street ? r.street + ', ' : '')}${esc(r.area)} · ${esc(tv('cat.', r.category))} · ${esc(r.submitted_at)}${r.status === 'Invalid' ? ` · <b style="color:var(--rd)">${esc(T('tap_fix'))}</b>` : ''}</small></li>`).join('')
      : `<li style="cursor:default;grid-template-columns:1fr"><span class="note">${esc(T('none_yet'))}</span></li>`;
  } catch (e) { $('mylist').innerHTML = `<li class="err">${esc(e.message)}</li>`; }
}
$('mylist').addEventListener('click', e => { const li = e.target.closest('li[data-id]'); if (!li) return; $('tid').value = li.dataset.id; location.hash = '#track'; });
$('gofile').addEventListener('click', () => { location.hash = '#file'; });

/* ---------- track ---------- */
const notice = (status, r) => T('n_' + status, { id: r.id, dept: tv('dept.', r.department), area: r.area });
function returnedPanel(r) {
  return `<div class="returned"><h2>${esc(T('ret_title'))}</h2><p style="margin:0 0 6px">${esc(localNote(r.photo_note) || T('ret_default'))}</p>
    <p class="note" style="margin:0 0 10px">${esc(T('ret_help'))}</p>
    <form id="rf" class="tools" style="margin:0"><input type="file" id="rphoto" accept="image/*" aria-label="${esc(T('photo'))}">
    <button type="submit">${esc(T('resub_photo'))}</button><button type="button" class="alt" id="rnophoto">${esc(T('resub_nophoto'))}</button></form><div id="rmsg"></div></div>`;
}
async function resubmit(id, withPhoto) {
  const fd = new FormData();
  if (withPhoto) { const f = $('rphoto').files[0]; if (!f) { $('rmsg').innerHTML = `<div class="err">${esc(T('choose_photo'))}</div>`; return; } fd.append('photo', f); }
  else fd.append('remove_photo', '1');
  $('rmsg').innerHTML = `<p class="note">${esc(withPhoto ? T('checking_new') : T('resubmitting'))}</p>`;
  try {
    const r = await api(`/api/complaints/${encodeURIComponent(id)}/resubmit`, { method: 'POST', body: fd });
    if (r.status === 'Invalid') { $('rmsg').innerHTML = `<div class="err">${esc(T('also_rejected'))} ${esc(localNote(r.reason))}</div>`; return; }
    track(null, true);
  } catch (e) { $('rmsg').innerHTML = `<div class="err">${esc(e.message)}</div>`; }
}
async function track(e, force) {
  e && e.preventDefault && e.preventDefault();
  const id = $('tid').value.trim().toUpperCase(), o = $('tout');
  if (!id) { o.innerHTML = ''; return; }
  if (!force && !e && o.querySelector('#rphoto')?.files.length) return;  // don't wipe a photo the citizen is about to resubmit
  try {
    const { complaint: r, history } = await api('/api/complaints/' + encodeURIComponent(id));
    const invalid = r.status === 'Invalid', k = invalid ? -1 : STEPS.indexOf(r.status), u = r.priority, when = {};
    history.forEach(h => { when[h.status] = h.changed_at; });
    const acc = r.gps_accuracy ? ` (±${Math.round(r.gps_accuracy)} m)` : '';
    const loc = r.location_src === 'GPS'
      ? `${esc(T('loc_gps', { acc }))} · <a href="${esc(r.map_url)}" target="_blank" rel="noopener">${esc(T('open_maps'))}</a>`
      : esc(T('loc_approx'));
    const photo = !r.photo ? esc(tv('place.', 'None')) : r.photo_check === 'relevant' ? `<span class="ok">${esc(T('ph_verified'))}</span>`
      : r.photo_check === 'irrelevant' ? `<span class="od">${esc(T('ph_rejected'))}</span>` : `<span class="warn">${esc(T('ph_unchecked'))}</span>`;
    const due = invalid ? esc(T('on_hold')) : r.status === 'Resolved' ? esc(r.resolved_at)
      : r.hours_left > 0 ? esc(T('hrs_left', { h: r.hours_left })) : `<span class="od">${esc(T('overdue', { h: -r.hours_left }))}</span>`;
    o.innerHTML = (invalid ? returnedPanel(r) : '') + `<div class="trk"><b>${esc(T('complaint_no', { id: r.id }))}</b><span>${esc(tv('cat.', r.category))} | ${esc(T('priority'))}: <b style="color:${col[u]}">${esc(prio(u))} (${r.effective_score})</b></span></div>
    <div class="pan"><p style="margin:0 0 10px">“${esc(r.text)}”</p>
    <ol class="steps">${STEPS.map((s, i) => `<li class="${i < k || r.status === 'Resolved' ? 'done' : i === k ? 'now' : ''}"><b>${i + 1}</b>${esc(tv('status.', s))}${when[s] && !invalid ? `<small>${esc(when[s].slice(5))}</small>` : ''}</li>`).join('')}</ol>
    <div class="g2b" style="margin:0"><dl style="margin:0"><dt>${esc(T('street'))}</dt><dd>${esc(r.street || '—')}</dd>
    <dt>${esc(T('area'))}</dt><dd>${esc(T('area_zone', { area: r.area, zone: zoneName(r.zone) }))}</dd><dt>${esc(T('location'))}</dt><dd>${loc}</dd>
    <dt>${esc(T('department'))}</dt><dd>${esc(tv('dept.', r.department))}</dd><dt>${esc(T('photo'))}</dt><dd>${photo}</dd>
    <dt>${esc(T('reports'))}</dt><dd>${esc(T('citizens_n', { n: r.report_count }))}</dd>
    <dt>${esc(r.status === 'Resolved' ? T('resolved_l') : T('deadline'))}</dt><dd>${due}</dd></dl>
    <div><h2>${esc(T('notifications'))}</h2><ul class="notes">${history.slice().reverse().map(h => `<li>${esc(notice(h.status, r))}<br><span class="note">${esc(h.changed_at)}</span></li>`).join('')}</ul></div></div></div>`;
    if (invalid) {
      $('rf').addEventListener('submit', ev => { ev.preventDefault(); resubmit(r.id, true); });
      $('rnophoto').addEventListener('click', () => resubmit(r.id, false));
    }
  } catch (err) { o.innerHTML = `<div class="pan">${esc(err.message)}</div>`; }
}
$('tf').addEventListener('submit', track);

/* ---------- routing + live refresh ---------- */
const show = PG.router(['file', 'mine', 'track'], async name => {
  view = name;
  if (name === 'mine') renderMine();
  if (name === 'track') {
    if (!$('tid').value) { try { const mine = await api('/api/my-complaints'); if (mine[0]) $('tid').value = mine[0].id; } catch (e) {} }
    track();
  }
});
setInterval(() => { if (document.hidden) return; if (view === 'track') track(); if (view === 'mine') renderMine(); }, 15000);
showZone(); emptySlip(); show();
}
