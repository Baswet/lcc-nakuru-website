/* The LCC Event Stage. Banners come from api/banners.php (Event Banner Manager); the ones built into the page are shown first. */
(function () {
  var d = document, box = d.querySelector('[data-stage]');
  if (!box) return;
  var view = box.querySelector('.es-view'), film = box.querySelector('.es-film'), say = box.querySelector('[data-say]'), hold = box.querySelector('[data-hold]');
  var T = JSON.parse(box.querySelector('[data-seed]').textContent), seed = T.items, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var items = [], at = 0, slides = [], tabs = [], stop = false, seen = false, over = false, focus = false, tick = 0;
  var M = 'January February March April May June July August September October November December'.split(' ');
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  function fill(t, v) { return t.replace(/\{\{#(\w+)\}\}([\s\S]*?)\{\{\/\1\}\}/g, function (_, k, x) { return v[k] ? x : ''; }).replace(/\{\{(\w+)\}\}/g, function (_, k) { return /^(rt|it|et)$/.test(k) ? v[k] : esc(v[k]); }); }
  function small(p) { return /assets\/(uploads|img\/stage)\//.test(p) ? p.replace(/\.webp$/, '-s.webp') : p; }
  function ends(b) {
    var s = b.start_time || '', e = b.end_time || (s >= '18:00' ? '06:00' : '23:59'), x = b.end || b.start, t = Date.parse(x + 'T' + e + ':00+03:00');
    if (x === b.start && s && e <= s) t += 864e5;
    var u = b.show_until ? Date.parse(b.show_until.slice(0, 16) + ':00+03:00') : t;
    return Math.min(t, u);
  }
  function look(b, i, n) {
    var a = b.start.split('-').map(Number), z = (b.end || b.start).split('-').map(Number), one = b.start === (b.end || b.start), near = a[0] === z[0] && a[1] === z[1], v = {}, k;
    for (k in b) v[k] = b[k];
    var mz = M[z[1] - 1] + ' ' + z[0], ext = function (u) { return /^http/.test(u || '') ? ' rel="noopener" target="_blank"' : ''; }, h = (b.start_time || '').split(':');
    var clock = b.start_time && one ? (h[0] % 12 || 12) + ':' + h[1] + (h[0] < 12 ? ' am' : ' pm') : '';
    v.i = i; v.n = i + 1; v.of = n; v.kind = b.poster && !b.desktop ? 'poster' : b.fit === 'whole' ? 'whole' : 'fill';
    v.art = b.desktop || b.poster; v.arts = small(v.art); v.m = b.desktop ? b.mobile : ''; v.ms = small(v.m || ''); v.thumb = small(b.poster || b.desktop); v.src = i ? 'data-src' : 'src';
    v.d1 = a[2]; v.m1 = one || near ? '' : M[a[1] - 1] + (a[0] !== z[0] ? ' ' + a[0] : ''); v.d2 = one ? '' : z[2]; v.m2 = mz;
    v.when = one ? a[2] + ' ' + mz : near ? a[2] + ' to ' + z[2] + ' ' + mz : a[2] + ' ' + M[a[1] - 1] + ' to ' + z[2] + ' ' + mz;
    v.where = [clock && b.venue ? clock + ',' : clock, b.venue].filter(Boolean).join(' '); v.to = b.countdown ? b.start + 'T' + (b.start_time || '00:00') + ':00+03:00' : '';
    v.rt = ext(b.register_url); v.it = ext(b.info_url); v.et = ext(b.extra_url); return v;
  }
  function load(s) { if (!s) return; [].forEach.call(s.querySelectorAll('[data-src]'), function (i) { if (i.hasAttribute('data-srcset')) i.srcset = i.getAttribute('data-srcset'); i.src = i.getAttribute('data-src'); i.removeAttribute('data-src'); i.removeAttribute('data-srcset'); }); }
  function count() {
    var now = Date.now();
    slides.forEach(function (s, i) {
      var c = s.querySelector('.es-cd'), b = items[i], go = Date.parse(b.start + 'T' + (b.start_time || '00:00') + ':00+03:00') - now;
      s.querySelector('.es-now').hidden = go > 0;
      if (!c) return;
      if (go <= 0) { c.hidden = true; c.style.display = 'none'; return; }
      var x = Math.floor(go / 1000), n = [Math.floor(x / 86400), Math.floor(x / 3600) % 24, Math.floor(x / 60) % 60, x % 60];
      [].forEach.call(c.querySelectorAll('b'), function (e, k) { if (e.textContent !== String(n[k])) { e.textContent = n[k]; e.nextElementSibling.textContent = ['day', 'hour', 'minute', 'second'][k] + (n[k] === 1 ? '' : 's'); } });
    });
    if (items.some(function (b) { return ends(b) <= now; })) draw(items);
  }
  function wait() { box.classList.toggle('wait', !seen || over || focus || d.hidden); box.classList.toggle('play', !stop && !still && items.length > 1); }
  function draw(list, keep) {
    var now = Date.now(), id = items[at] && items[at].id;
    items = list.filter(function (b) { return ends(b) > now; });
    box.hidden = !items.length; if (!items.length) { clearInterval(tick); return; }
    if (!keep) {
      var V = items.map(function (b, i) { return look(b, i, items.length); });
      view.innerHTML = V.map(function (v) { return fill(T.slide, v); }).join(''); film.innerHTML = V.map(function (v) { return fill(T.tab, v); }).join('');
    }
    slides = [].slice.call(view.children); tabs = [].slice.call(film.children); at = Math.max(0, items.map(function (b) { return b.id; }).indexOf(id));
    box.classList.toggle('one', items.length < 2); box.classList.remove('go'); set(at); count(); wait();
  }
  function set(i) {
    var old = at; at = (i + items.length) % items.length;
    slides.forEach(function (s, k) { s.classList.toggle('on', k === at); s.classList.toggle('out', k === old && old !== at); s.inert = k !== at; });
    tabs.forEach(function (t, k) { var b = t.firstElementChild; t.classList.toggle('on', k === at); if (k === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    box.style.setProperty('--sec', Math.max(4, Math.min(20, items[at].seconds || 8)) + 's'); box.querySelector('.es-n').innerHTML = '<b>' + (at + 1) + '</b> / ' + items.length;
    if (seen) { load(slides[at]); load(slides[(at + 1) % slides.length]); }
    var t = tabs[at]; if (film.scrollWidth > film.clientWidth) film.scrollTo({ left: t.offsetLeft - (film.clientWidth - t.offsetWidth) / 2, behavior: still ? 'auto' : 'smooth' });
  }
  function go(i, hand) {
    if ((i + items.length) % items.length === at) return;
    var next = slides[(i + items.length) % items.length], im = next.querySelector('.es-art img'), run = function () { box.classList.add('go'); set(i); if (hand) say.textContent = items[at].title; };
    load(next); if (im.decode && !im.complete) { var done = false, one = function () { if (!done) { done = true; run(); } }; im.decode().then(one, one); setTimeout(one, 1500); } else run();
  }
  film.addEventListener('animationend', function (ev) { if (ev.target.className === 'es-run') go(at + 1); });
  film.addEventListener('click', function (ev) { var b = ev.target.closest('[data-go]'); if (b) go(+b.getAttribute('data-go'), true); });
  [].forEach.call(box.querySelectorAll('[data-step]'), function (b) { b.onclick = function () { go(at + +b.getAttribute('data-step'), true); }; });
  hold.onclick = function () { stop = !stop; hold.setAttribute('aria-pressed', stop); hold.setAttribute('aria-label', stop ? 'Play the events' : 'Pause the events'); wait(); };
  if (still) hold.hidden = true;
  box.addEventListener('keydown', function (ev) { if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { ev.preventDefault(); go(at + (ev.key === 'ArrowRight' ? 1 : -1), true); } });
  box.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') { over = true; wait(); } }); box.addEventListener('pointerleave', function () { over = false; wait(); });
  box.addEventListener('focusin', function (ev) { focus = ev.target.matches(':focus-visible'); wait(); }); box.addEventListener('focusout', function () { focus = false; wait(); });
  d.addEventListener('visibilitychange', wait);
  var x0 = null, y0; view.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
  view.addEventListener('touchend', function (ev) { if (x0 === null) return; var t = ev.changedTouches[0], x = t.clientX - x0, y = t.clientY - y0; x0 = null; if (Math.abs(x) > 45 && Math.abs(x) > Math.abs(y) * 1.4) go(at + (x < 0 ? 1 : -1), true); });
  function start() { seen = true; load(slides[at]); load(slides[(at + 1) % slides.length]); wait(); }
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { if (es[0].isIntersecting) start(); else { seen = false; wait(); } }, { rootMargin: '0px 0px -25% 0px' }).observe(view); else start();
  items = seed; var fresh = seed.every(function (b) { return ends(b) > Date.now(); }); draw(seed, fresh);
  tick = setInterval(count, 1000);
  var pv = /[?&]stage-preview=([\w-]+)/.exec(location.search);
  if (location.protocol !== 'file:') fetch('api/banners.php' + (pv ? '?preview=' + pv[1] : ''), { cache: 'no-cache', credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j || !j.items) return;
    if (pv) { var id = j.items[0]; id.end = id.end || id.start; ends = function () { return Infinity; }; draw([id]); box.scrollIntoView(); setTimeout(function () { box.scrollIntoView(); }, 900); return; }
    var sort = function (a) { return JSON.stringify(a.map(function (b) { return Object.keys(b).sort().map(function (k) { return [k, b[k]]; }); })); };
    if (sort(j.items) !== sort(seed)) { clearInterval(tick); draw(j.items); tick = setInterval(count, 1000); }
  }).catch(function () {});
})();
