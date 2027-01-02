/* Media kit di Nomarin: crea un PDF A4 di due pagine nel browser, con i numeri già decifrati dalla pagina /statistiche/.
   Nessun dato lascia il dispositivo. Testi fissi qui sotto; contatti e numero di articoli arrivano dal sito. */
window.mediaKit = async (fonti, info) => {
  const MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
  const G = 864e5, nf = new Intl.NumberFormat('it-IT', {useGrouping: 'always'}), ms = (s) => Date.parse(s + 'T00:00:00Z'), iso = (t) => new Date(t).toISOString().slice(0, 10);
  const esteso = (s) => `${+s.slice(8)} ${MESI[+s.slice(5, 7) - 1]} ${s.slice(0, 4)}`;
  const pulito = (s) => String(s).replace(/[^\u0020-\u007e\u00a0-\u017f\u2010-\u2026\u20ac]/g, '').replace(/\s+/g, ' ').trim();

  // Numeri: ultimi 30 giorni fino al giorno dell'export
  const fino = fonti.visite[fonti.visite.length - 1].aggiornato, da = iso(ms(fino) - 29 * G), prima = iso(ms(fino) - 59 * G);
  const somma = (r) => r.reduce((t, x) => t + x.visite, 0);
  const gruppi = (r, k) => { const m = new Map(); for (const x of r) m.set(x[k], (m.get(x[k]) || 0) + x.visite); const t = somma(r) || 1; return [...m].map(([nome, n]) => ({nome, n, q: Math.round(n / t * 100)})).sort((a, b) => b.n - a.n); };
  const mese30 = fonti.visite.filter((r) => r.giorno >= da), pub30 = fonti.pubblico.filter((r) => r.giorno >= da);
  const articoli = mese30.filter((r) => r.argomento !== 'Pagine del sito');
  const visite = somma(mese30), precedenti = somma(fonti.visite.filter((r) => r.giorno >= prima && r.giorno < da));
  const disp = gruppi(pub30.filter((r) => r.tipo === 'dispositivo'), 'voce'), paesi = gruppi(pub30.filter((r) => r.tipo === 'paese'), 'voce');
  const quota = (l, nomi) => { const t = l.reduce((s, x) => s + x.n, 0) || 1; return Math.round(l.filter((x) => nomi.includes(x.nome)).reduce((s, x) => s + x.n, 0) / t * 100); };
  const primo = fonti.visite.reduce((m, r) => r.giorno < m ? r.giorno : m, fino), mesi = [];
  for (let d = new Date(ms(fino.slice(0, 7) + '-01')); mesi.length < 12 && iso(+d).slice(0, 7) >= primo.slice(0, 7); d.setUTCMonth(d.getUTCMonth() - 1)) {
    const k = iso(+d).slice(0, 7); mesi.unshift({k, nome: MESI[d.getUTCMonth()].slice(0, 3), n: somma(fonti.visite.filter((r) => r.giorno.startsWith(k)))});
  }
  const parziale = iso(ms(fino) + G).slice(0, 7) === fino.slice(0, 7);

  // Documento
  const {jsPDF} = window.jspdf, W = 210, M = 18, L = W - 2 * M;
  const pdf = new jsPDF({unit: 'mm', format: 'a4', compress: true});
  const base64 = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error('rete'); const b = new Uint8Array(await r.arrayBuffer()); let s = ''; for (let i = 0; i < b.length; i += 8192) s += String.fromCharCode(...b.subarray(i, i + 8192)); return btoa(s); };
  const [f4, f6, foto] = await Promise.all([base64('/assets/fonts/geist-400.ttf'), base64('/assets/fonts/geist-600.ttf'), base64('/assets/images/avatar.jpeg').then((b) => 'data:image/jpeg;base64,' + b)]);
  pdf.addFileToVFS('g4.ttf', f4); pdf.addFont('g4.ttf', 'Geist', 'normal');
  pdf.addFileToVFS('g6.ttf', f6); pdf.addFont('g6.ttf', 'Geist', 'bold');
  pdf.setProperties({title: 'Nomarin, media kit', author: 'Mr. Claus', subject: 'Media kit del blog nomar.in', creator: 'nomar.in'});
  pdf.setLanguage?.('it-IT');
  const NERO = '#141414', GRIGIO = '#666666', CHIARO = '#f3f3f3', ROSSO = '#ff0a22';
  const testo = (s, x, y, o = {}) => {
    pdf.setFont('Geist', o.b ? 'bold' : 'normal'); pdf.setFontSize(o.s || 10.5); pdf.setTextColor(o.c || NERO);
    let r = o.w ? pdf.splitTextToSize(pulito(s), o.w) : [pulito(s)];
    if (o.righe && r.length > o.righe) { r = r.slice(0, o.righe); r[o.righe - 1] = r[o.righe - 1].replace(/[\s,.:;]+\S*$/, '') + '…'; }
    const h = (o.s || 10.5) * .3528 * (o.i || 1.45);
    r.forEach((t, i) => pdf.text(t, x, y + i * h, {align: o.a || 'left'}));
    if (o.url) pdf.link(x, y - h * .75, pdf.getTextWidth(r[0]), h, {url: o.url});
    return y + r.length * h;
  };
  const logo = (x, y, k) => { // il logo del sito, in scala
    pdf.setFillColor(NERO);
    const p = [[75, 100], [124, 100], [217, 219], [217, 129], [194, 129], [194, 100], [270, 100], [270, 129], [249, 129], [249, 290], [231, 291], [128, 159], [128, 261], [151, 261], [151, 290], [75, 290], [75, 261], [96, 261], [96, 129], [75, 129]];
    pdf.lines(p.slice(1).map((q, i) => [(q[0] - p[i][0]) * k, (q[1] - p[i][1]) * k]), x, y, [1, 1], 'F', true);
    pdf.setFillColor(ROSSO); pdf.circle(x + (308 - 75) * k, y + (269 - 100) * k, 24 * k, 'F');
  };
  const piede = (n) => { testo(`Numeri aggiornati al ${esteso(fino)}`, M, 285, {s: 8.5, c: GRIGIO}); testo(`${n} di 2`, W - M, 285, {s: 8.5, c: GRIGIO, a: 'right'}); };
  const barre = (righe, x, y, w) => {
    const max = righe[0]?.n || 1;
    for (const r of righe) {
      testo(r.nome, x, y, {s: 9.5, w: w - 24, righe: 1}); testo(`${nf.format(r.n)}  (${r.q < 1 ? '<1' : r.q}%)`, x + w, y, {s: 9.5, b: 1, a: 'right'});
      pdf.setFillColor(CHIARO); pdf.rect(x, y + 1.9, w, 1.7, 'F'); pdf.setFillColor(NERO); pdf.rect(x, y + 1.9, Math.max(.5, w * r.n / max), 1.7, 'F');
      y += 10.4;
    }
    return y;
  };

  // Pagina 1: chi, cosa, numeri principali, contatti
  logo(M, 18, .055);
  testo(`Media kit, ${MESI[+fino.slice(5, 7) - 1]} ${fino.slice(0, 4)}`, W - M, 25, {c: GRIGIO, a: 'right'});
  let y = testo('Tecnologia, finanza personale e corsa, raccontate per esperienza.', M, 54, {s: 30, b: 1, w: L, i: 1.14});
  const pf = pdf.getImageProperties(foto), lato = 32;
  y += 4;
  pdf.addImage(foto, 'JPEG', M, y, lato, lato * pf.height / pf.width);
  const xt = M + lato + 8;
  let t = testo('Nomarin è il blog di Mr. Claus', xt, y + 5, {s: 14, b: 1});
  t = testo('Vive a Torino, è papà e corre. Su Nomarin racconta i dispositivi e i servizi che compra e usa, come gestisce i propri soldi e i suoi allenamenti, con pregi e difetti.', xt, t + .5, {w: L - lato - 8, c: '#333333'});
  y = Math.max(y + lato * pf.height / pf.width, t) + 14;

  const col = (L - 12) / 3;
  [['Tecnologia', 'Dispositivi, app, domotica e servizi provati nella vita di tutti i giorni.'],
   ['Finanza personale', 'Conti, carte, risparmi e investimenti: un’esperienza diretta, non una consulenza.'],
   ['Running', 'Allenamenti, gare e attrezzatura di un runner amatoriale.']].forEach(([a, b], i) => {
    const x = M + i * (col + 6);
    pdf.setFillColor(ROSSO); pdf.circle(x + 1.1, y - 1.5, 1.1, 'F');
    testo(a, x + 4.5, y, {s: 12, b: 1}); testo(b, x, y + 6.5, {s: 9.5, w: col, c: '#444444'});
  });
  y += 32;

  pdf.setFillColor(NERO); pdf.roundedRect(M, y, L, 50, 4, 4, 'F');
  testo(`Gli ultimi 30 giorni, dal ${esteso(da)} al ${esteso(fino)}`, M + 8, y + 10, {s: 9.5, c: '#bdbdbd'});
  const c4 = (L - 16) / 4;
  [[nf.format(visite), `visite alle pagine (${nf.format(precedenti)} nei 30 giorni prima)`],
   [quota(paesi, ['Italia']) + '%', 'delle visite dall’Italia'],
   [quota(disp, ['iPhone o iPad', 'Android']) + '%', 'delle visite da telefono o tablet'],
   [nf.format(info.articoli), `articoli in archivio dal ${info.anno}, corse comprese`]].forEach(([a, b], i) => {
    const x = M + 8 + i * c4; testo(a, x, y + 25, {s: 25, b: 1, c: '#ffffff'}); testo(b, x, y + 32, {s: 8.8, w: c4 - 5, c: '#d6d6d6', i: 1.35});
  });
  y += 66;
  testo('Parliamone', M, y, {s: 14, b: 1});
  testo('Per proposte e collaborazioni:', M, y + 8, {c: '#444444'});
  testo(info.email, M, y + 16, {s: 15, b: 1, url: 'mailto:' + info.email});
  let yc = y;
  for (const [nome, v, url] of [['Sito', 'nomar.in', 'https://nomar.in'], ...info.canali]) {
    testo(nome, M + L / 2 + 8, yc, {c: GRIGIO}); testo(v, M + L / 2 + 34, yc, {b: 1, url}); yc += 7;
  }
  piede(1);

  // Pagina 2: i dettagli
  pdf.addPage();
  logo(M, 18, .055);
  testo('I numeri del blog', M, 45, {s: 22, b: 1});
  testo('Visite alle pagine, mese per mese', M, 57, {s: 12, b: 1});
  const base = 103, alto = 34, passo = L / mesi.length, max = Math.max(1, ...mesi.map((m) => m.n)), lb = Math.min(passo * .68, 14);
  mesi.forEach((m, i) => {
    const x = M + i * passo + (passo - lb) / 2, h = Math.max(.3, alto * m.n / max), ultimo = parziale && i === mesi.length - 1;
    pdf.setFillColor(ultimo ? '#b5b5b5' : NERO); pdf.rect(x, base - h, lb, h, 'F');
    testo(nf.format(m.n), x + lb / 2, base - h - 1.6, {s: 8.5, b: 1, a: 'center'});
    testo(m.nome + (ultimo ? '*' : ''), x + lb / 2, base + 5, {s: 8.5, c: GRIGIO, a: 'center'});
  });
  pdf.setDrawColor('#cccccc'); pdf.setLineWidth(.2); pdf.line(M, base, W - M, base);
  const note = [primo.slice(8) !== '01' && mesi[0].k === primo.slice(0, 7) && `Statistiche disponibili dal ${esteso(primo)}.`, parziale && `* Mese in corso, fino al ${esteso(fino)}.`].filter(Boolean).join(' ');
  testo(note, M, base + 11, {s: 8.5, c: GRIGIO});

  testo('Gli articoli più letti negli ultimi 30 giorni', M, 127, {s: 12, b: 1});
  barre(gruppi(articoli, 'pagina').slice(0, 5), M, 135, L);
  const m2 = (L - 12) / 2, x2 = M + m2 + 12;
  testo('Argomenti più letti', M, 197, {s: 12, b: 1}); barre(gruppi(articoli, 'argomento').slice(0, 4), M, 205, m2);
  testo('Da dove arrivano', x2, 197, {s: 12, b: 1}); barre(gruppi(mese30.filter((r) => r.provenienza !== 'Interno'), 'provenienza').slice(0, 4), x2, 205, m2);
  pdf.setDrawColor('#dddddd'); pdf.line(M, 251, W - M, 251);
  testo('Come leggere i numeri. Una visita è una pagina aperta: chi legge tre articoli conta tre visite, quindi il totale non è il numero di lettori. “Diretto o sconosciuto” indica chi scrive l’indirizzo o arriva da app che non dichiarano la provenienza. La provenienza esclude i passaggi interni al blog. Fonte: GoatCounter.', M, 257, {s: 8.8, w: L, c: '#555555'});
  piede(2);
  return new File([pdf.output('blob')], `nomarin-media-kit-${fino}.pdf`, {type: 'application/pdf'});
};
