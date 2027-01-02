/* Pagina privata /statistiche/: i dati sono cifrati e si aprono solo nel browser, con la password.
   chiavi.json: chiave pubblica e chiave privata cifrata con la password (PBKDF2 + AES-GCM).
   dati.json: dati compressi e cifrati (AES-GCM) con una chiave chiusa dalla chiave pubblica (RSA-OAEP). */
(() => {
const daB64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
const $ = (id) => document.getElementById(id);

async function apri(password) {
  const leggi = async (f) => { const r = await fetch('/statistiche/' + f, {cache: 'no-cache'}); if (!r.ok) throw new Error('rete'); return r.json(); };
  const [k, d] = await Promise.all([leggi('chiavi.json'), leggi('dati.json')]);
  const s = crypto.subtle;
  const base = await s.importKey('raw', new TextEncoder().encode(password.normalize('NFC')), 'PBKDF2', false, ['deriveKey']);
  const kek = await s.deriveKey({name: 'PBKDF2', hash: 'SHA-256', salt: daB64(k.sale), iterations: k.giri}, base, {name: 'AES-GCM', length: 256}, false, ['decrypt']);
  let pkcs8;
  try { pkcs8 = await s.decrypt({name: 'AES-GCM', iv: daB64(k.iv)}, kek, daB64(k.privata)); } catch { throw new Error('password'); }
  const privata = await s.importKey('pkcs8', pkcs8, {name: 'RSA-OAEP', hash: 'SHA-256'}, false, ['decrypt']);
  const dek = await s.importKey('raw', await s.decrypt('RSA-OAEP', privata, daB64(d.chiave)), 'AES-GCM', false, ['decrypt']);
  const gz = await s.decrypt({name: 'AES-GCM', iv: daB64(d.iv)}, dek, daB64(d.dati));
  return new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
}
const carica = (src) => new Promise((ok, no) => { const e = document.createElement('script'); e.src = src; e.onload = ok; e.onerror = () => no(new Error('rete')); document.head.append(e); });

$('accesso').addEventListener('submit', async (e) => {
  e.preventDefault();
  const b = $('apri'), esito = $('esito');
  b.disabled = true; esito.textContent = 'Apro…';
  try {
    const [dati] = await Promise.all([apri($('password').value), window.d3 || carica('/assets/js/d3.min.js')]);
    $('password').value = ''; esito.textContent = '';
    $('accesso').hidden = true; $('report').hidden = false;
    report(dati); $('titolo').focus();
  } catch (x) {
    console.error(x);
    esito.textContent = x.message === 'password' ? 'Password sbagliata. Riprova.' : x.message === 'rete' ? 'Dati non raggiungibili. Riprova tra poco.' : 'Non riesco ad aprire i dati con questo browser.';
  }
  b.disabled = false;
});
$('blocca').addEventListener('click', () => location.reload());

function report(fonti) {
// Piccolo motore: calcoli dai dati, disegni sugli elementi data-draw, filtri.
const calcoli = {}, disegni = [], ascolti = [], filtri = {};
let memo = {};
const dash = {
  colors: ['var(--ink)'], params: () => filtri,
  calc: (id, c) => { calcoli[id] = c; },
  data: (id) => memo[id] ??= {status: 'ok', data: fonti[id] ?? calcoli[id].fn(...calcoli[id].inputs.map((i) => dash.data(i).data))},
  draw: (nome, fn) => { if (fn) disegni.push([nome, fn]); else disegna(nome); },
  onData: (fn) => ascolti.push(fn),
  setParams: (p) => { Object.assign(filtri, p); aggiorna(); }
};
const disegna = (solo) => { for (const [n, fn] of disegni) if (!solo || n === solo) document.querySelectorAll(`#report [data-draw="${n}"]`).forEach(fn); };
const aggiorna = () => { memo = {}; ascolti.forEach((f) => f()); disegna(); };

const MESI = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
const nf = new Intl.NumberFormat('it-IT', {maximumFractionDigits: 1, useGrouping: 'always'});

dash.calc('periodi', {
  title: 'Visite per periodo', description: 'Somma delle visite per settimana, mese o anno, compresi i periodi a zero.',
  inputs: ['visite'],
  fn: (visite) => {
    if (!visite.length) return [];
    const vista = dash.params().vista || 'settimana', G = 864e5;
    const M = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
    const L = ['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'];
    const ms = (s) => Date.parse(s + 'T00:00:00Z'), iso = (t) => new Date(t).toISOString().slice(0, 10);
    const d = (t) => `${new Date(t).getUTCDate()} ${M[new Date(t).getUTCMonth()]}`;
    const fino = visite[visite.length - 1].aggiornato, primo = d3.min(visite, (r) => r.giorno);
    const inizio = (s) => vista === 'anno' ? s.slice(0, 4) + '-01-01' : vista === 'mese' ? s.slice(0, 7) + '-01' : iso(ms(s) - ((new Date(ms(s)).getUTCDay() + 6) % 7) * G);
    const n = d3.rollup(visite, (v) => d3.sum(v, (r) => r.visite), (r) => inizio(r.giorno)), out = [];
    for (let da = inizio(primo); da <= fino;) {
      const t = new Date(ms(da)), y = t.getUTCFullYear(), m = t.getUTCMonth();
      const dopo = iso(vista === 'anno' ? Date.UTC(y + 1, 0, 1) : vista === 'mese' ? Date.UTC(y, m + 1, 1) : ms(da) + 7 * G), a = iso(ms(dopo) - G);
      const etichetta = vista === 'anno' ? String(y) : vista === 'mese' ? `${L[m]} ${y}` : `${d(ms(da))} – ${d(ms(a))} ${a.slice(0, 4)}`;
      out.push({periodo: da, etichetta, visite: n.get(da) || 0, da, a, giorni: Math.round((ms(a < fino ? a : fino) - ms(da > primo ? da : primo)) / G) + 1, in_corso: fino < a ? 'sì' : 'no'});
      da = dopo;
    }
    return out;
  }
});
dash.calc('scelta', {
  title: 'Periodo scelto', description: 'Il periodo selezionato nel menu, di solito l’ultimo.',
  inputs: ['periodi'],
  fn: (periodi) => {
    const p = dash.params().scelto;
    if (p === 'tutto') return [{periodo: 'tutto'}];
    const s = periodi.find((r) => r.periodo === p) || periodi[periodi.length - 1];
    return s ? [s] : [];
  }
});
const filtro = (fonte, titolo) => dash.calc(fonte + '_periodo', {
  title: titolo, description: 'Le righe del file che cadono nel periodo scelto.',
  inputs: [fonte, 'scelta'],
  fn: (righe, scelta) => {
    const s = scelta[0];
    if (!s || s.periodo === 'tutto') return s ? righe : [];
    return righe.filter((r) => r.giorno >= s.da && r.giorno <= s.a);
  }
});
filtro('visite', 'Visite nel periodo scelto');
filtro('pubblico', 'Dispositivi e paesi nel periodo scelto');

dash.calc('articoli', {
  title: 'Visite per articolo', description: 'Esclude home, archivio e altre pagine di servizio.', inputs: ['visite_periodo'],
  fn: (visite) => {
    const a = visite.filter((r) => r.argomento !== 'Pagine del sito'), tot = d3.sum(a, (r) => r.visite);
    return d3.rollups(a, (v) => d3.sum(v, (r) => r.visite), (r) => r.pagina).map(([voce, n]) => ({voce, visite: n, quota: Math.round(n / tot * 100)})).sort((x, y) => y.visite - x.visite || d3.ascending(x.voce, y.voce));
  }
});
dash.calc('fonti', {
  title: 'Arrivi per provenienza', description: 'Solo arrivi da fuori: esclusi i passaggi interni al blog.', inputs: ['visite_periodo'],
  fn: (visite) => {
    const a = visite.filter((r) => r.provenienza !== 'Interno'), tot = d3.sum(a, (r) => r.visite);
    return d3.rollups(a, (v) => d3.sum(v, (r) => r.visite), (r) => r.provenienza).map(([voce, n]) => ({voce, visite: n, quota: Math.round(n / tot * 100)})).sort((x, y) => y.visite - x.visite || d3.ascending(x.voce, y.voce));
  }
});
dash.calc('argomenti', {
  title: 'Visite per argomento', inputs: ['visite_periodo'],
  fn: (visite) => {
    const tot = d3.sum(visite, (r) => r.visite);
    return d3.rollups(visite, (v) => d3.sum(v, (r) => r.visite), (r) => r.argomento).map(([voce, n]) => ({voce, visite: n, quota: Math.round(n / tot * 100)})).sort((x, y) => y.visite - x.visite || d3.ascending(x.voce, y.voce));
  }
});
dash.calc('dispositivi', {
  title: 'Visite per dispositivo', inputs: ['pubblico_periodo'],
  fn: (pubblico) => {
    const a = pubblico.filter((r) => r.tipo === 'dispositivo'), tot = d3.sum(a, (r) => r.visite);
    return d3.rollups(a, (v) => d3.sum(v, (r) => r.visite), (r) => r.voce).map(([voce, n]) => ({voce, visite: n, quota: Math.round(n / tot * 100)})).sort((x, y) => y.visite - x.visite);
  }
});
dash.calc('paesi', {
  title: 'Visite per paese', description: 'I primi sei paesi, gli altri sommati.', inputs: ['pubblico_periodo'],
  fn: (pubblico) => {
    const a = pubblico.filter((r) => r.tipo === 'paese'), tot = d3.sum(a, (r) => r.visite);
    const t = d3.rollups(a, (v) => d3.sum(v, (r) => r.visite), (r) => r.voce).sort((x, y) => y[1] - x[1]);
    const out = t.length > 7 ? [...t.slice(0, 6), ['Altri paesi', d3.sum(t.slice(6), (r) => r[1])]] : t;
    return out.map(([voce, n]) => ({voce, visite: n, quota: Math.round(n / tot * 100)}));
  }
});
dash.calc('andamento', {
  title: 'Visite per giorno o per mese', description: 'Giorni della settimana o del mese scelto, mesi se è scelto un anno o tutto il periodo.', inputs: ['visite_periodo', 'scelta', 'visite'],
  fn: (righe, scelta, visite) => {
    const s = scelta[0]; if (!s || !visite.length) return [];
    const M = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'], g = ['dom','lun','mar','mer','gio','ven','sab'];
    const fino = visite[visite.length - 1].aggiornato, primo = d3.min(visite, (r) => r.giorno), vista = dash.params().vista || 'settimana';
    const tutto = s.periodo === 'tutto', mesi = tutto || vista === 'anno', lung = mesi ? 7 : 10;
    const da = tutto || s.da < primo ? primo : s.da, a = tutto || s.a > fino ? fino : s.a;
    const n = d3.rollup(righe, (v) => d3.sum(v, (r) => r.visite), (r) => r.giorno.slice(0, lung)), out = [];
    for (let t = new Date(Date.parse((mesi ? da.slice(0, 7) + '-01' : da) + 'T00:00:00Z')); t.toISOString().slice(0, 10) <= a; mesi ? t.setUTCMonth(t.getUTCMonth() + 1) : t.setUTCDate(t.getUTCDate() + 1)) {
      const k = t.toISOString().slice(0, lung), m = M[t.getUTCMonth()], gg = g[t.getUTCDay()];
      out.push({periodo: k, breve: mesi ? m : vista === 'mese' ? String(t.getUTCDate()) : gg, etichetta: mesi ? `${m} ${t.getUTCFullYear()}` : `${gg} ${t.getUTCDate()} ${m}`, visite: n.get(k) || 0});
    }
    return out;
  }
});
dash.calc('riepilogo', {
  title: 'I numeri in sintesi', description: 'Totale, media e primi posti del periodo scelto, con il confronto con il periodo prima.',
  inputs: ['periodi', 'scelta', 'visite_periodo', 'articoli', 'fonti', 'visite'],
  fn: (periodi, scelta, righe, articoli, fonti, visite) => {
    const s = scelta[0]; if (!s) return [];
    const tutto = s.periodo === 'tutto', i = periodi.findIndex((r) => r.periodo === s.periodo);
    const tot = d3.sum(righe, (r) => r.visite), giorni = tutto ? d3.sum(periodi, (r) => r.giorni) : s.giorni;
    const prima = !tutto && i > 0 ? periodi[i - 1].visite : null;
    const u = visite[visite.length - 1].aggiornato, [a, m, g] = u.split('-').map(Number);
    const M = ['gen','feb','mar','apr','mag','giu','lug','ago','set','ott','nov','dic'];
    return [{visite: tot, giorni, media: Math.round(tot / giorni * 10) / 10, prima, differenza: prima === null ? null : tot - prima,
      articolo: articoli[0]?.voce ?? 'Nessuno', articolo_visite: articoli[0]?.visite ?? 0,
      fonte: fonti[0]?.voce ?? 'Nessuna', fonte_quota: fonti[0]?.quota ?? 0,
      interne: d3.sum(righe.filter((r) => r.provenienza === 'Interno'), (r) => r.visite), fino: `${g} ${M[m - 1]} ${a}`}];
  }
});

const riga = () => { const r = dash.data('riepilogo'); return r.status === 'ok' ? r.data?.[0] : null; };
const sc = () => { const r = dash.data('scelta'); return r.status === 'ok' ? r.data?.[0] : null; };
dash.draw('num', (el) => { const r = riga(); el.textContent = r ? nf.format(r[el.dataset.field]) : '—'; });
dash.draw('testo', (el) => { const r = riga(); el.textContent = r ? r[el.dataset.field] : '—'; });
const PRIMA = {settimana: 'della settimana prima', mese: 'del mese prima', anno: 'dell’anno prima'};
const vista = () => dash.params().vista || 'settimana';
dash.draw('quando', (el) => {
  const s = sc(), v = vista();
  el.textContent = !s ? '—' : s.periodo === 'tutto' ? 'Da quando esistono le statistiche,' : (v === 'anno' ? 'Nel ' : v === 'mese' ? (s.etichetta[0] === 'a' ? 'Ad ' : 'A ') : 'Nella settimana ') + s.etichetta + (s.in_corso === 'sì' ? ', ancora in corso,' : '');
});
dash.draw('confronto', (el) => {
  const r = riga();
  if (!r) { el.textContent = '—'; return; }
  const d = r.differenza, p = PRIMA[vista()];
  el.textContent = d === null ? '' : d === 0 ? `, tante quante quelle ${p}` : `, ${nf.format(Math.abs(d))} in ${d > 0 ? 'più' : 'meno'} ${p}`;
});
dash.draw('variazione', (el) => {
  const r = riga(), s = sc();
  if (!r || !s) { el.textContent = '—'; return; }
  if (r.differenza === null) { el.textContent = s.periodo === 'tutto' ? 'in tutto il periodo' : 'nessun periodo precedente da confrontare'; return; }
  const b = document.createElement('span'), corso = s.in_corso === 'sì';
  b.className = r.differenza > 0 ? 'vn-up' : r.differenza < 0 && !corso ? 'vn-down' : '';
  b.textContent = (r.differenza > 0 ? '▲ +' : r.differenza < 0 ? '▼ −' : '= ') + nf.format(Math.abs(r.differenza));
  el.replaceChildren(b, ` rispetto alle ${nf.format(r.prima)} ${PRIMA[vista()]}${corso ? ' (periodo ancora in corso)' : ''}`);
});
dash.draw('periodo', (sel) => {
  const s = dash.data('periodi'), righe = s.status === 'ok' ? [...s.data].reverse() : [];
  sel.replaceChildren(...righe.map((r) => new Option(r.etichetta + (r.in_corso === 'sì' ? ' (in corso)' : ''), r.periodo)), new Option('Tutto il periodo', 'tutto'));
  sel.value = sc()?.periodo ?? 'tutto';
  sel.onchange = () => dash.setParams({scelto: sel.value});
});
const bottoni = document.querySelectorAll('#vista button');
bottoni.forEach((b) => b.addEventListener('click', () => dash.setParams({vista: b.dataset.vista, scelto: ''})));
dash.onData(() => bottoni.forEach((b) => b.setAttribute('aria-pressed', b.dataset.vista === vista())));

function lista(el, id, max) {
  const r = dash.data(id);
  if (r.status !== 'ok') { el.textContent = r.status === 'error' ? 'Dati non disponibili.' : ''; return; }
  const righe = (r.data || []).slice(0, max), top = d3.max(righe, (d) => d.visite) || 1;
  if (!righe.length) { el.textContent = 'Nessuna visita in questo periodo.'; return; }
  el.replaceChildren(...righe.map((d) => {
    const box = document.createElement('div'), nome = document.createElement('span'), val = document.createElement('span'), n = document.createElement('b'), q = document.createElement('small'), tr = document.createElement('div'), b = document.createElement('i');
    box.className = 'vn-row'; nome.textContent = d.voce; n.textContent = nf.format(d.visite);
    const dove = 'voce=' + encodeURIComponent(d.voce);
    for (const [e, f] of [[n, 'visite'], [q, 'quota']]) { e.dataset.source = id; e.dataset.field = f; e.dataset.where = dove; }
    q.textContent = (d.quota < 1 ? '<1' : d.quota) + '%';
    if (d.quota < 1) for (const k of ['source', 'field', 'where']) delete q.dataset[k];
    val.append(n, q); tr.className = 'vn-track'; b.style.width = d.visite / top * 100 + '%'; b.style.background = dash.colors[0]; tr.append(b);
    box.append(nome, val, tr); return box;
  }));
}
dash.draw('lista', (el) => lista(el, el.dataset.source, 8));
let tutti = false;
dash.draw('articoli', (el) => lista(el, 'articoli', tutti ? 999 : 10));
document.querySelectorAll('#tutti-articoli').forEach((b) => b.addEventListener('click', () => {
  tutti = !tutti; b.setAttribute('aria-pressed', tutti);
  b.querySelectorAll('span').forEach((s, i) => { s.hidden = tutti ? i === 0 : i === 1; });
  dash.draw('articoli');
}));

function barre(el, righe, o) {
  const w = el.clientWidth, h = 210, m = {t: 22, b: 24, l: 34, r: 2};
  el.replaceChildren();
  if (!w || !righe.length) return;
  const x = d3.scaleBand(righe.map((d) => d[o.chiave]), [m.l, w - m.r]).paddingInner(o.stretto ? .25 : .35);
  const y = d3.scaleLinear([0, d3.max(righe, (d) => d.visite) || 1], [h - m.b, m.t]).nice(4);
  const svg = d3.select(el).append('svg').attr('height', h).attr('viewBox', `0 0 ${w} ${h}`).attr('role', 'img').attr('aria-label', o.aria);
  for (const t of y.ticks(4).filter(Number.isInteger)) {
    svg.append('line').attr('x1', m.l).attr('x2', w).attr('y1', y(t)).attr('y2', y(t)).style('stroke', t ? 'var(--cds-chart-grid)' : 'var(--cds-chart-axis)');
    svg.append('text').attr('x', m.l - 6).attr('y', y(t) + 4).attr('text-anchor', 'end').text(nf.format(t));
  }
  const bw = Math.min(x.bandwidth(), 56), bx = (d) => x(d[o.chiave]) + (x.bandwidth() - bw) / 2;
  const tip = document.createElement('div'); tip.className = 'vn-tip'; tip.hidden = true; el.append(tip);
  svg.selectAll('path').data(righe).join('path').style('fill', (d) => o.colore(d)).attr('d', (d) => {
    const a = bx(d), t = y(d.visite), z = y(0), r = Math.min(4, bw / 2, z - t);
    return `M${a},${z}V${t + r}Q${a},${t} ${a + r},${t}H${a + bw - r}Q${a + bw},${t} ${a + bw},${t + r}V${z}Z`;
  });
  svg.selectAll('.v').data(righe.filter(o.valore)).join('text').attr('class', 'v').attr('text-anchor', 'middle').attr('x', (d) => Math.min(bx(d) + bw / 2, w - 12)).attr('y', (d) => y(d.visite) - 6).style('fill', 'var(--color-fg)').style('font-weight', 600).text((d) => nf.format(d.visite));
  let ultimo = -99;
  righe.forEach((d, i) => { const t = o.asse(d, i, righe), c = x(d[o.chiave]) + x.bandwidth() / 2; if (!t || c - ultimo < 34 || c > w - 10) return; ultimo = c; svg.append('text').attr('x', c).attr('y', h - 6).attr('text-anchor', 'middle').text(t); });
  svg.selectAll('rect').data(righe).join('rect').attr('x', (d) => x(d[o.chiave]) - x.step() * x.paddingInner() / 2).attr('width', x.step()).attr('y', 0).attr('height', h).style('fill', 'transparent').style('cursor', o.clic ? 'pointer' : null)
    .on('pointerenter pointermove', (e, d) => {
      const b = document.createElement('b'); b.textContent = `${nf.format(d.visite)} ${d.visite === 1 ? 'visita' : 'visite'}`;
      tip.replaceChildren(b, d.etichetta); tip.hidden = false;
      tip.style.left = Math.max(0, Math.min(w - tip.offsetWidth, x(d[o.chiave]) + x.bandwidth() / 2 - tip.offsetWidth / 2)) + 'px';
      tip.style.top = Math.max(0, y(d.visite) - tip.offsetHeight - 24) + 'px';
    }).on('pointerleave', () => { tip.hidden = true; }).on('click', (e, d) => o.clic?.(d));
}
dash.draw('grafico-periodi', (el) => {
  const r = dash.data('periodi'), s = sc()?.periodo, v = vista();
  if (r.status !== 'ok') { el.textContent = r.status === 'error' ? 'Dati non disponibili.' : ''; return; }
  const top = d3.max(r.data, (d) => d.visite), mese = (d) => MESI[+d.periodo.slice(5, 7) - 1];
  barre(el, r.data, {chiave: 'periodo', stretto: v === 'settimana', aria: `Visite per ${v}, massimo ${top}`,
    colore: (d) => s === 'tutto' || d.periodo === s ? dash.colors[0] : 'var(--cds-chart-muted)', valore: (d) => v !== 'settimana' || d.periodo === s || s === 'tutto' && d.visite === top,
    asse: (d, i, a) => v === 'anno' ? d.etichetta : v === 'mese' || !i || a[i - 1].periodo.slice(5, 7) !== d.periodo.slice(5, 7) ? mese(d) : '',
    clic: (d) => dash.setParams({scelto: d.periodo})});
});
dash.draw('grafico-andamento', (el) => {
  const r = dash.data('andamento');
  if (r.status !== 'ok') { el.textContent = r.status === 'error' ? 'Dati non disponibili.' : ''; return; }
  const top = d3.max(r.data, (d) => d.visite);
  barre(el, r.data, {chiave: 'periodo', stretto: r.data.length > 12, aria: 'Visite: ' + r.data.map((d) => `${d.etichetta} ${d.visite}`).join(', '), colore: () => dash.colors[0], valore: (d) => r.data.length <= 12 || d.visite === top, asse: (d) => d.breve});
});

// Media kit: il PDF nasce qui nel browser, dai dati già aperti.
let pdf;
const esitoMk = $('mk-esito'), scarica = (f) => { const a = document.createElement('a'), u = URL.createObjectURL(f); a.href = u; a.download = f.name; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); };
$('mediakit').addEventListener('click', async (e) => {
  const b = e.currentTarget;
  b.disabled = true; esitoMk.textContent = 'Preparo il PDF…';
  try {
    if (!pdf) {
      if (!window.jspdf) await carica('/assets/js/jspdf.umd.min.js');
      if (!window.mediaKit) await carica('/assets/js/mediakit.js');
      const t = $('mk-info'), canali = [...t.content.querySelectorAll('a')].map((a) => [a.textContent, '@' + a.href.replace(/\/+$/, '').split('/').pop(), a.href]);
      pdf = await window.mediaKit(fonti, {articoli: +t.dataset.articoli, anno: t.dataset.anno, email: t.dataset.email, canali});
    }
    scarica(pdf);
    const puo = !!navigator.canShare?.({files: [pdf]});
    $('condividi').hidden = !puo;
    esitoMk.textContent = `PDF scaricato: ${pdf.name}.` + (puo ? ' Con “Condividi il PDF” puoi allegarlo subito a un’email.' : ' Ora puoi allegarlo a un’email.');
  } catch (x) { console.error(x); esitoMk.textContent = 'Non sono riuscito a creare il PDF. Riprova tra poco.'; }
  b.disabled = false;
});
$('condividi').addEventListener('click', () => navigator.share({files: [pdf], title: 'Nomarin, media kit'}).catch((x) => { if (x.name !== 'AbortError') esitoMk.textContent = 'Condivisione non riuscita: usa il file scaricato.'; }));

aggiorna();
let larghezza = innerWidth;
addEventListener('resize', () => { if (innerWidth !== larghezza) { larghezza = innerWidth; disegna(); } });
}
})();
