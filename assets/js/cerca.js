(function () {
  var idx = lunr(function () {
    this.use(lunr.it);
    this.ref('id');
    this.field('title', { boost: 5 });
    this.field('excerpt');
    this.field('categories');
    this.field('tags');
    store.forEach(function (d, i) {
      this.add({ id: i, title: d.title, excerpt: d.excerpt, categories: d.categories, tags: d.tags });
    }, this);
  });
  var campo = document.getElementById('search');
  var elenco = document.getElementById('results');
  var conta = document.getElementById('conta');

  function el(tag, classe, testo) {
    var e = document.createElement(tag);
    if (classe) e.className = classe;
    if (testo) e.textContent = testo;
    return e;
  }

  function cerca() {
    var parole = campo.value.toLowerCase().split(lunr.tokenizer.separator).filter(Boolean);
    elenco.textContent = '';
    conta.textContent = '';
    if (!parole.length) return;
    var trovati = idx.query(function (q) {
      parole.forEach(function (p) {
        q.term(p, { boost: 100 });
        q.term(p, { usePipeline: false, wildcard: lunr.Query.wildcard.TRAILING, boost: 10 });
        if (p.length > 4) q.term(p, { usePipeline: false, editDistance: 1, boost: 1 });
      });
    });
    conta.textContent = trovati.length === 1 ? '1 risultato' : trovati.length + ' risultati';
    trovati.slice(0, 40).forEach(function (r) {
      var d = store[r.ref], a = el('a', 'riga'), tx = el('div');
      a.href = d.url;
      tx.appendChild(el('h3', '', d.title));
      tx.appendChild(el('p', 'm', d.excerpt.trim().split(/\s+/).slice(0, 24).join(' ') + '…'));
      a.appendChild(el('span', 'm', (d.categories || [])[0]));
      a.appendChild(tx);
      elenco.appendChild(a);
    });
  }

  document.getElementById('cerca').addEventListener('submit', function (e) { e.preventDefault(); cerca(); });
  campo.addEventListener('input', cerca);
  campo.value = new URLSearchParams(location.search).get('q') || '';
  cerca();
})();
