/* Sermons page and the homepage "Watch & worship" band. Records come from api/sermons.php (Sermon Manager); the ones built into the page are shown first. */
(function () {
  var d = document, seed = d.querySelector('[data-sermons]'); if (!seed) return;
  var T = JSON.parse(seed.textContent), $ = function (s, r) { return (r || d).querySelector(s); }, all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };
  var lib = $('[data-library]'), list = $('[data-list]'), q = $('#q'), cat = 'all', cap = 12, M = 'January February March April May June July August September October November December'.split(' ');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function fill(t, v) { return t.replace(/\{\{#(\w+)\}\}([\s\S]*?)\{\{\/\1\}\}/g, function (_, k, x) { return v[k] ? x : ''; }).replace(/\{\{(\w+)\}\}/g, function (_, k) { return k === 'off' ? '' : esc(v[k]); }); }
  function small(p) { return /assets\/(uploads|img\/stage)\//.test(p) ? p.replace(/\.webp$/, '-s.webp') : p; }
  var KEYS = ['id', 'title', 'speaker', 'category', 'date', 'minutes', 'description', 'thumb', 'moment'];
  function mark(V) { /* the same sum as mark() in tools/sermon_page.py */
    var h = 2166136261, b = new TextEncoder().encode(V.map(function (v) { return KEYS.map(function (k) { return v[k] ? String(v[k]) : ''; }).join('|') + (v.featured ? '|1' : '|0'); }).join('\n'));
    for (var i = 0; i < b.length; i++) h = Math.imul(h ^ b[i], 16777619) >>> 0; return String(h);
  }
  function look(v, lead) {
    var a = v.date.split('-').map(Number), m = +v.minutes || 0, s = v.speaker || '', y = 'https://i.ytimg.com/vi/' + v.id + '/', t = v.thumb || '', o = {}, k; for (k in v) o[k] = v[k];
    o.who = s && v.title.indexOf(s) > -1 ? '' : s; o.lead = t || y + (v.moment ? 'maxres' + v.moment : 'maxresdefault') + '.jpg'; o.scene = small(t) || y + (v.moment ? 'maxres' + v.moment : 'hqdefault') + '.jpg'; o.big = t || y + 'maxresdefault.jpg'; o.mid = small(t) || y + 'hqdefault.jpg'; o.low = small(t) || y + 'mqdefault.jpg'; o.base = v.title.split(' · ')[0];
    o.day = a[2]; o.month = M[a[1] - 1]; o.year = a[0]; o.len = [m > 59 ? Math.floor(m / 60) + ' h' : '', m % 60 ? m % 60 + ' min' : ''].filter(Boolean).join(' '); o.find = (v.title + ' ' + s + ' ' + (v.series || '')).toLowerCase().trim();
    o.note = [o.who, (T.cats || {})[v.category], a[2] + ' ' + o.month.slice(0, 3) + ' ' + a[0]].filter(Boolean).join(' · '); o.by = [o.who, v.category === 'service' ? 'Sunday service' : 'Message'].filter(Boolean).join(' · ');
    o.pic = lead ? o.big : o.low; o.w = lead ? 1280 : 320; o.h = lead ? 720 : 180; o.frame = t ? '' : y + (lead ? 'maxres2.jpg' : 'mq2.jpg'); return o;
  }
  function sundays(V) { var seen = {}; return V.filter(function (v) { if ((v.category !== 'sermon' && v.category !== 'service') || seen[v.date]) return false; return seen[v.date] = true; }); }
  /* YouTube sends a small grey picture when a video has no large one: use the smaller real picture instead */
  function pics(r) { all('img[data-alt]', r).forEach(function (i) { var f = function () { if (i.naturalWidth && i.naturalWidth < 200 && i.src !== i.getAttribute('data-alt')) i.src = i.getAttribute('data-alt'); }; i.addEventListener('load', f); i.addEventListener('error', function () { if (i.src !== i.getAttribute('data-alt')) i.src = i.getAttribute('data-alt'); }); if (i.complete) f(); }); }
  function hover(r) { /* homepage: pointing at a picture shows a frame from the same video */
    all('img[data-frame]', r).forEach(function (im) { var a = im.src, b = im.getAttribute('data-frame'), pre; if (!b) return;
      im.parentNode.addEventListener('pointerenter', function (ev) { if (ev.pointerType !== 'mouse') return; pre = new Image(); pre.onload = function () { if (pre && pre.naturalWidth > 200) im.src = b; }; pre.src = b; a = /default/.test(im.src) ? im.src : a; }); im.parentNode.addEventListener('pointerleave', function () { pre = null; if (im.src === b) im.src = a; }); });
  }
  function apply(move) {
    var t = q.value.trim().toLowerCase(), n = 0, L = all('li', list), first = null;
    L.forEach(function (x) { var ok = (cat === 'all' || x.getAttribute('data-cat') === cat) && (!t || x.getAttribute('data-find').indexOf(t) > -1); if (ok) n++; x.hidden = !ok || n > cap; if (!x.hidden && n === cap - 11 && ok) first = x; });
    $('[data-more]').hidden = n <= cap; $('[data-none]').hidden = n > 0; $('[data-count]').textContent = n ? 'Showing ' + Math.min(cap, n) + ' of ' + n : 'Nothing found'; if (move && first) $('a', first).focus();
  }
  function pick(k) { cat = k; cap = 12; all('[data-show]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-show') === k)); }); apply(); }
  function draw(V, pv) {
    if (T.lead) { var S5 = sundays(V).slice(0, 5), w = $('[data-watch]'); if (!S5.length) return; w.firstElementChild.outerHTML = fill(T.lead, look(S5[0], true)); $('ol', w).innerHTML = S5.slice(1).map(function (v) { return fill(T.line, look(v)); }).join(''); pics(w); hover(w); return; }
    var S = sundays(V), one = pv || V.filter(function (v) { return v.featured; })[0] || S[0]; if (!one) return;
    var F = $('[data-first]'); F.innerHTML = fill(T.first, look(one)); pics(F);
    $('[data-recent]').innerHTML = S.filter(function (v) { return v.id !== one.id && v.date !== one.date; }).slice(0, 8).map(function (v) { return fill(T.recent, look(v)); }).join('');
    list.innerHTML = V.map(function (v) { return fill(T.row, look(v)); }).join(''); var n = { all: V.length }; V.forEach(function (v) { n[v.category] = (n[v.category] || 0) + 1; }); all('[data-n]').forEach(function (x) { x.textContent = n[x.getAttribute('data-n')] || 0; }); apply();
  }
  if (lib) {
    all('[data-show]').forEach(function (b) { b.onclick = function () { pick(b.getAttribute('data-show')); }; }); q.oninput = function () { cap = 12; apply(); };
    $('[data-more]').onclick = function () { cap += 12; apply(true); }; all('.wx-cols [data-pick]').forEach(function (a) { a.addEventListener('click', function () { q.value = ''; pick(a.getAttribute('data-pick')); }); });
    var rail = $('[data-recent]'); all('[data-by]').forEach(function (b) { b.onclick = function () { rail.scrollBy({ left: b.getAttribute('data-by') * rail.clientWidth * .8, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }; });
    var ends = function () { var b = all('[data-by]'); b[0].disabled = rail.scrollLeft < 8; b[1].disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 8; }; rail.addEventListener('scroll', ends, { passive: true }); addEventListener('resize', ends); ends(); apply();
  } else hover(d);
  pics(d);
  if (location.protocol === 'file:') return;
  var pv = lib && /[?&]sermon-preview=([\w-]{11})/.exec(location.search);
  fetch('api/sermons.php' + (pv ? '?preview=' + pv[1] : ''), { cache: 'no-cache', credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j || !j.items || !j.items.length) return; if (pv && j.preview) { draw(j.items, j.preview); $('[data-first]').scrollIntoView(); return; } if (mark(j.items) !== T.mark) draw(j.items);
  }).catch(function () {});
})();
