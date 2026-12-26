(function () {
  // Filtri della home
  var filtri = document.querySelector('.fl'), elenco = document.getElementById('elenco');
  if (filtri && elenco) {
    filtri.hidden = false;
    filtri.addEventListener('click', function (e) {
      var scelto = e.target.closest('button');
      if (!scelto) return;
      filtri.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b === scelto); });
      var titolo = null, visibili = 0;
      Array.prototype.forEach.call(elenco.children, function (el) {
        if (el.classList.contains('off')) return;
        if (el.classList.contains('y')) {
          if (titolo) titolo.hidden = !visibili;
          titolo = el; visibili = 0;
        } else {
          el.hidden = !!scelto.dataset.f && el.dataset.c !== scelto.dataset.f;
          if (!el.hidden) visibili++;
        }
      });
      if (titolo) titolo.hidden = !visibili;
    });
  }

  // Indice degli articoli con almeno tre titoli
  var titoli = document.querySelectorAll('.e-content h2[id]');
  var indice = document.querySelector('.toc');
  if (indice && titoli.length > 2) {
    titoli.forEach(function (h) {
      var a = document.createElement('a');
      a.href = '#' + h.id;
      a.textContent = h.textContent;
      indice.appendChild(a);
    });
    indice.hidden = false;
  }

  // Le foto riempiono il riquadro; loghi e schermate PNG, copertine dei libri e immagini piccole restano interi
  document.querySelectorAll('[data-cov] img').forEach(function (img) {
    function adatta() {
      var foto = !/\.png($|\?)/i.test(img.src);
      if (foto && img.naturalWidth >= 600) img.parentNode.classList.add('piena');
    }
    if (img.complete) adatta(); else img.addEventListener('load', adatta);
  });

  // Tre o più immagini di fila diventano una galleria
  document.querySelectorAll('.e-content img').forEach(function (img) {
    if (img.closest('.gal') || img.classList.contains('doppia')) return;
    var gruppo = [img], n = img.nextSibling;
    while (n && (n.nodeName === 'IMG' || n.nodeName === 'BR' || (n.nodeType === 3 && !n.data.trim()))) {
      if (n.nodeName === 'IMG') gruppo.push(n);
      n = n.nextSibling;
    }
    if (gruppo.length < 3) return;
    var g = document.createElement('span');
    g.className = 'gal';
    img.parentNode.insertBefore(g, img);
    gruppo.forEach(function (i) { g.appendChild(i); });
  });
})();
