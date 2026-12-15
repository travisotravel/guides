/* Safari lodge finder: country → region → lodges, with style and Fora Reserve filters and a pick list for Ryan. */
(function () {
  var D = window.SAFARI_LODGES, T = (window.SAFARI || {}).tiers || [];
  var IMG = '../assets/img/safari/';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var tierOf = function (id) { for (var i = 0; i < T.length; i++) if (T[i].id === id) return T[i]; return { name: id, kind: '' }; };
  var countries = []; D.regions.forEach(function (r) { if (countries.indexOf(r.c) < 0) countries.push(r.c); });
  var S = { c: 'All', r: '', t: 'all', res: false, q: '' }, picked = [];
  function ga(n, p) { try { if (typeof gtag === 'function') gtag('event', n, p || {}); } catch (e) {} }

  function match(l) {
    if (S.t !== 'all' && l.t !== S.t) return false;
    if (S.res && !l.res) return false;
    if (S.q) { var reg = D.regions.filter(function (r) { return r.id === l.r; })[0]; var hay = (l.n + ' ' + l.w + ' ' + l.b + ' ' + reg.n + ' ' + reg.c).toLowerCase(); if (hay.indexOf(S.q.toLowerCase()) < 0) return false; }
    return true;
  }
  function regionsShown() { return D.regions.filter(function (r) { return S.c === 'All' || r.c === S.c; }); }

  function drawBar() {
    $('[data-countries]').innerHTML = ['All'].concat(countries).map(function (c) {
      return '<button type="button" class="sf-pill' + (S.c === c ? ' on' : '') + '" aria-pressed="' + (S.c === c) + '" data-c="' + esc(c) + '">' + esc(c === 'All' ? 'All countries' : c) + '</button>';
    }).join('');
    $('[data-tiers]').innerHTML = [['all', 'All styles']].concat(T.map(function (t) { return [t.id, t.name]; })).map(function (t) {
      return '<button type="button" data-t="' + t[0] + '" class="' + (S.t === t[0] ? 'on' : '') + '" aria-pressed="' + (S.t === t[0]) + '">' + esc(t[1]) + '</button>';
    }).join('');
    $('[data-regions]').innerHTML = regionsShown().map(function (r) {
      var n = D.lodges.filter(function (l) { return l.r === r.id && match(l); }).length;
      return '<button type="button" class="sl-reg" data-r="' + r.id + '" aria-pressed="' + (S.r === r.id) + '" style="background-image:url(\'' + IMG + r.ph + '.webp\')"><span class="ct">' + n + ' lodge' + (n === 1 ? '' : 's') + '</span><span><small>' + esc(r.c) + '</small><b>' + esc(r.n) + '</b><i>' + esc(r.note) + '</i></span></button>';
    }).join('');
  }

  function card(l) {
    var t = tierOf(l.t), on = picked.indexOf(l.n) > -1;
    var ph = l.img ? '<div class="ph" role="img" aria-label="' + esc(l.n) + '" style="background-image:url(\'' + esc(l.img) + '\')">' + (l.res ? '<span class="resv">FORA RESERVE</span>' : '') + '</div>' : '';
    return '<article class="sl-card">' + ph + '<div class="b"><span class="sl-tier"><img src="' + IMG + 'tier-' + l.t + '.webp" alt="">' + esc(t.name) + ' · ' + esc(t.kind) + '</span><h3>' + esc(l.n) + '</h3><p>' + esc(l.w) + '</p>' +
      (l.b ? '<p class="best"><b>Best for</b>' + esc(l.b) + '</p>' : '') +
      '<div class="sl-foot"><span style="font-size:12.5px;color:var(--muted)">' + (l.res ? '✦ Fora Reserve perks' : '✦ Traviso perks when available') + '</span><button type="button" class="sl-ask' + (on ? ' on' : '') + '" data-pick="' + esc(l.n) + '" aria-pressed="' + on + '">' + (on ? '✓ Added' : '+ Ask Ryan') + '</button></div></div></article>';
  }

  function drawOut() {
    var regs = S.r ? D.regions.filter(function (r) { return r.id === S.r; }) : regionsShown(), html = '', total = 0;
    regs.forEach(function (r) {
      var ls = D.lodges.filter(function (l) { return l.r === r.id && match(l); });
      if (!ls.length) return;
      total += ls.length;
      var brief = !S.r && !S.q && S.c === 'All', extra = brief && ls.length > 3 ? ls.length - 3 : 0;
      if (extra) ls = ls.slice(0, 3);
      var trips = r.trips.length ? '<span class="trips">' + r.trips.map(function (t) { return '<a href="../safari-finder/' + t.s + '/">' + esc(t.n) + ' →</a>'; }).join('') + '</span>' : '';
      html += '<section class="sl-group" id="' + r.id + '"><div class="sl-gh"><h2><small>' + esc(r.c) + '</small>' + esc(r.n) + '</h2><p>' + esc(r.note) + trips + '</p></div><div class="sl-grid">' + ls.map(card).join('') + '</div>' + (extra ? '<button type="button" class="sl-more" data-r="' + r.id + '">See all ' + (extra + 3) + ' lodges in ' + esc(r.n) + ' →</button>' : '') + '</section>';
    });
    if (!total) html = '<div class="sl-empty">No lodges match those filters. <button type="button" class="sl-ask" data-reset>Clear filters</button></div>';
    $('[data-out]').innerHTML = html + '<div class="sl-picked' + (picked.length ? ' on' : '') + '"><span><b>' + picked.length + '</b> lodge' + (picked.length === 1 ? '' : 's') + ' picked: ' + esc(picked.join(', ')) + '</span><a class="btn" href="#plan" data-send>Send to Ryan</a></div>';
  }
  function draw() { drawBar(); drawOut(); }

  function fromHash() {
    var h = location.hash.replace('#', '');
    var r = D.regions.filter(function (x) { return x.id === h; })[0];
    if (r) { S.r = r.id; S.c = r.c; draw(); var el = document.getElementById('lodges'); if (el) el.scrollIntoView(); }
  }

  document.addEventListener('click', function (e) {
    var b;
    if ((b = e.target.closest('[data-c]'))) { S.c = b.getAttribute('data-c'); S.r = ''; draw(); return; }
    if ((b = e.target.closest('[data-t]'))) { S.t = b.getAttribute('data-t'); draw(); return; }
    if ((b = e.target.closest('[data-r]'))) {
      var id = b.getAttribute('data-r'); S.r = S.r === id ? '' : id; draw(); ga('safari_lodges_region', { region: id });
      if (S.r) { try { history.replaceState(null, '', '#' + S.r); } catch (x) {} var g = document.getElementById(S.r); if (g) g.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
      return;
    }
    if ((b = e.target.closest('[data-pick]'))) { var n = b.getAttribute('data-pick'), i = picked.indexOf(n); if (i > -1) picked.splice(i, 1); else picked.push(n); drawOut(); return; }
    if (e.target.closest('[data-reset]')) { S = { c: 'All', r: '', t: 'all', res: false, q: '' }; $('[data-q]').value = ''; $('[data-reserve]').checked = false; draw(); return; }
    if (e.target.closest('[data-send]')) {
      var ta = document.querySelector('#plan textarea');
      if (ta && picked.length && ta.value.indexOf(picked[0]) < 0) ta.value = 'Lodges I like: ' + picked.join(', ') + '\n' + ta.value;
      ga('safari_lodges_send', { count: picked.length });
    }
  });
  $('[data-reserve]').addEventListener('change', function (e) { S.res = e.target.checked; draw(); });
  $('[data-q]').addEventListener('input', function (e) { S.q = e.target.value.trim(); S.r = ''; draw(); });
  window.addEventListener('hashchange', fromHash);
  draw(); fromHash();
})();
