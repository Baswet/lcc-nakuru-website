/* About hero and the family ribbon. Without this file the page is complete and still. */
(function () {
  var d = document, w = window, still = matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* The Gathering: photographs turn around the circle; scrolling opens it to the whole screen */
  var ah = d.querySelector('[data-ah]');
  if (ah) (function () {
    var f = [].slice.call(ah.querySelectorAll('.ah-f')), b = [].slice.call(ah.querySelectorAll('.ah-names button')), hand = ah.querySelector('.ah-hand');
    var at = 0, want = -1, busy = false, timer = 0, turns = 0, chosen = false, p = 0, lite = navigator.connection && navigator.connection.saveData;
    function load(i) { var m = f[i].querySelector('img'); if (m.dataset.src) { m.srcset = m.dataset.srcset; m.src = m.dataset.src; delete m.dataset.src; } return m.decode ? m.decode().catch(function () {}) : Promise.resolve(); }
    function free() { busy = false; if (want >= 0) { var n = want; want = -1; show(n); } } // a choice made mid-turn is kept
    function show(i) {
      if (busy) { want = i; return; } if (i === at) return; busy = true;
      load(i).then(function () {
        f.forEach(function (x) { x.classList.remove('was', 'go'); }); f[at].classList.add('was'); f[at].classList.remove('on'); f[i].classList.add('on');
        b.forEach(function (x, n) { x.setAttribute('aria-pressed', n === i); }); at = i;
        if (still) { free(); return; }
        f[i].classList.add('go'); hand.classList.remove('go'); void hand.getBoundingClientRect(); hand.classList.add('go');
        setTimeout(function () { f.forEach(function (x) { x.classList.remove('was', 'go'); }); free(); }, 2500);
      });
    }
    /* once round the four and home to the worship team, then it rests; a choice or a scroll ends it sooner */
    function next() { timer = setTimeout(function () { if (chosen) return; if (p < .04 && !d.hidden) { turns++; show((at + 1) % f.length); } if (turns < f.length) next(); }, turns ? 7000 : 5200); }
    b.forEach(function (x, i) { x.addEventListener('click', function () { chosen = true; clearTimeout(timer); show(i); }); });
    if (still) return;
    ah.classList.add('live');
    if (!lite) w.addEventListener('load', function () { next(); });
    var q = 0, mx = 0, my = 0, tx = 0, ty = 0;
    function draw() {
      q = 0; var r = ah.getBoundingClientRect(), top = parseFloat(getComputedStyle(ah.firstElementChild).top) || 0, run = ah.offsetHeight - ah.firstElementChild.offsetHeight;
      var n = Math.min(1, Math.max(0, (top - r.top) / (run * .82))), k = n * n * (3 - 2 * n);
      mx += (tx - mx) * .09; my += (ty - my) * .09;
      if (Math.abs(k - p) > .0004) { p = k; var H = ah.firstElementChild.offsetHeight; ah.style.setProperty('--p', k.toFixed(4)); ah.style.setProperty('--rad', k ? 'calc(var(--rr)*' + (1 - k).toFixed(4) + ' + ' + (Math.hypot(ah.offsetWidth, H) * k).toFixed(1) + 'px)' : ''); ah.classList.toggle('ah-gone', k > .4); }
      ah.style.setProperty('--mx', mx.toFixed(3)); ah.style.setProperty('--my', my.toFixed(3));
      if (Math.abs(tx - mx) + Math.abs(ty - my) > .004) ask();
    }
    function ask() { if (!q) q = requestAnimationFrame(draw); }
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); draw();
    if (matchMedia('(hover:hover) and (min-width:1081px)').matches) ah.addEventListener('pointermove', function (ev) { tx = ev.clientX / innerWidth * 2 - 1; ty = ev.clientY / innerHeight * 2 - 1; ask(); });
  })();

  /* The ribbon is a CSS movement. This only starts it when it is seen, rests it when it is not, and brings a focused photograph into view */
  [].forEach.call(d.querySelectorAll('[data-rb]'), function (r) {
    var win = r.querySelector('.rb-win'), track = r.querySelector('.rb-track');
    if (still || !w.IntersectionObserver || !track.getAnimations) { r.classList.add('go'); return; }
    new IntersectionObserver(function (es) { r.classList.toggle('go', es[0].isIntersecting); }, { threshold: .25 }).observe(win);
    r.addEventListener('focusin', function (ev) {
      var li = ev.target.closest('li'); if (!li || !ev.target.matches(':focus-visible')) return;
      r.classList.add('hold');
      var g = r.getAnimations({ subtree: true }).filter(function (x) { return /^rb-/.test(x.animationName); }), T = 84000, lo = 1600 + T * .26, hi = 1600 + T * .76;
      for (var i = 0; i < 18; i++) { var m = (lo + hi) / 2; g.forEach(function (x) { x.currentTime = m; }); var c = li.getBoundingClientRect(); if (c.left + c.width / 2 > innerWidth / 2) lo = m; else hi = m; }
    });
    r.addEventListener('focusout', function (ev) { if (!r.contains(ev.relatedTarget)) r.classList.remove('hold'); });
  });

  /* Momentum: the film climbs once from friendship to prayer, slowly, then rests. It waits under the mouse and out of sight; a sideways drag or swipe moves it by hand */
  var mm = d.querySelector('[data-mm]');
  if (mm) (function () {
    var film = mm.querySelector('.mm-film'), cs = getComputedStyle(mm), first = parseFloat(cs.getPropertyValue('--s')), end = parseFloat(cs.getPropertyValue('--len')) + (innerWidth > 760 ? -3.05 : -.75);
    var s = first, seen = false, over = false, held = null, last = 0, age = 0, raf = 0;
    function put(v) { s = Math.max(first - .25, Math.min(end, v)); mm.style.setProperty('--s', s.toFixed(4)); }
    function tick(t) {
      raf = 0; var dt = Math.min(.05, (t - last) / 1000 || 0); last = t;
      if (!over && !held) { age += dt; put(s + dt * (.085 + .5 * Math.exp(-age / .7)) * Math.min(1, (end - s) / .25 + .02)); }
      if (seen && s < end - .002) raf = requestAnimationFrame(tick);
    }
    function go() { if (!raf && !still && seen) { last = performance.now(); raf = requestAnimationFrame(tick); } }
    if (w.IntersectionObserver) new IntersectionObserver(function (es) { seen = es[0].isIntersecting; go(); }, { threshold: .35 }).observe(film);
    film.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') over = true; });
    film.addEventListener('pointerleave', function (ev) { if (ev.pointerType === 'mouse') { over = false; go(); } });
    film.addEventListener('pointerdown', function (ev) { if (ev.button) return; held = { x: ev.clientX, s: s, h: film.querySelector('li').offsetHeight }; film.setPointerCapture(ev.pointerId); film.classList.add('on'); });
    film.addEventListener('pointermove', function (ev) { if (held) put(held.s + (ev.clientX - held.x) / held.h); });
    ['pointerup', 'pointercancel'].forEach(function (n) { film.addEventListener(n, function () { held = null; film.classList.remove('on'); go(); }); });
  })();
})();

/* Life together: photographs near the screen are fetched before they drift in, and each opens in a viewer. A looping copy opens its original. */
(function () {
  var d = document, g = d.querySelector('[data-together]');
  if (!g) return;
  var all = [].slice.call(g.querySelectorAll('a.tg-t')), set = all.filter(function (a) { return a.hasAttribute('data-k'); }), box, at = 0, last;
  var fetchAll = function () { [].forEach.call(g.querySelectorAll('img'), function (i) { i.loading = 'eager'; }); };
  if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { fetchAll(); io.disconnect(); } }, { rootMargin: '900px 0px' }); io.observe(g); } else fetchAll();
  if (!window.HTMLDialogElement) return;
  var still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  function show(i, dir) {
    at = (i + set.length) % set.length;
    var a = set[at], im = box.querySelector('img'), go = box.querySelector('a');
    im.src = a.getAttribute('href'); im.alt = a.querySelector('img').alt;
    box.querySelector('figcaption').textContent = a.getAttribute('data-caption'); box.querySelector('.n').textContent = (at + 1) + ' / ' + set.length;
    go.href = a.getAttribute('data-link'); go.textContent = a.getAttribute('data-label') + ' \u2192';
    if (!still && im.animate) im.animate([{ opacity: 0, transform: dir ? 'translateX(' + dir * 70 + 'px) scale(.985)' : 'scale(.97)' }, { opacity: 1, transform: 'none' }], { duration: 650, easing: 'cubic-bezier(.22,1,.36,1)' });
  }
  function make() {
    box = d.createElement('dialog'); box.className = 'tg-v'; box.setAttribute('aria-label', 'Photo viewer');
    box.innerHTML = '<span class="n"></span><button type="button" aria-label="Previous photo">\u2039</button><figure><img alt=""><figcaption aria-live="polite"></figcaption><a></a></figure><button type="button" aria-label="Next photo">\u203a</button><button type="button" class="x" aria-label="Close">\u00d7</button>';
    d.body.appendChild(box);
    var b = box.querySelectorAll('button'), x0 = null;
    b[0].onclick = function () { show(at - 1, -1); }; b[1].onclick = function () { show(at + 1, 1); }; b[2].onclick = function () { box.close(); };
    box.querySelector('a').addEventListener('click', function () { last = null; box.close(); });
    box.addEventListener('click', function (ev) { if (ev.target === box) box.close(); });
    box.addEventListener('keydown', function (ev) { if (ev.key === 'ArrowLeft') show(at - 1, -1); if (ev.key === 'ArrowRight') show(at + 1, 1); });
    box.addEventListener('touchstart', function (ev) { x0 = ev.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (ev) { if (x0 === null) return; var m = ev.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(m) > 50) show(at + (m < 0 ? 1 : -1), m < 0 ? 1 : -1); });
    box.addEventListener('close', function () { d.documentElement.style.overflow = ''; if (last) last.focus({ preventScroll: true }); });
  }
  g.addEventListener('click', function (ev) {
    var a = ev.target.closest('a.tg-t');
    if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    ev.preventDefault(); if (!box) make(); last = a;
    var k = a.getAttribute('data-twin') || a.getAttribute('data-k');
    show(set.map(function (x) { return x.getAttribute('data-k'); }).indexOf(k), 0); d.documentElement.style.overflow = 'hidden'; box.showModal();
  });
})();
