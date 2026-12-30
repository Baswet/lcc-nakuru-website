/* "Faith grows together.": the wall of photographs moves right to left without a seam. Point at it, touch it, tab into it or press Pause and it waits.
   Without this file, or when someone prefers less movement, it is a row to scroll by hand. */
(function () {
  var S = document.querySelector('[data-hcx]'); if (!S) return;
  var w = S.querySelector('.hcx-w'), t = S.querySelector('.hcx-t'), hold = S.querySelector('[data-hold]'), box = S.querySelector('dialog'), A = [].slice.call(t.querySelectorAll('a'));
  var still = matchMedia('(prefers-reduced-motion:reduce)'), x = 0, v = 0, len = 0, last = 0, seen = false, run = 0, over = false, focus = false, held = false, drag = null, moved = 0, copies = [];

  function eager() { [].forEach.call(t.querySelectorAll('img'), function (i) { i.loading = 'eager'; }); }
  function size() { var f = t.children[0], c = copies[0]; if (c) len = c.offsetLeft - f.offsetLeft; }
  function put() { if (len) x = ((x % len) + len) % len; t.style.transform = 'translate3d(' + (-x).toFixed(2) + 'px,0,0)'; }
  function step(now) {
    run = 0; var dt = Math.min(64, now - last) / 1000; last = now;
    var want = drag || over || focus || held || box.open ? 0 : Math.max(34, Math.min(62, innerWidth * .042)); /* pixels a second */
    if (!drag) { v += (want - v) * Math.min(1, dt * 4.5); if (Math.abs(v) < .2 && !want) v = 0; x += v * dt; put(); }
    if (seen && (v || want || drag)) go();
  }
  function go() { if (!run && !still.matches && seen) { run = requestAnimationFrame(step); } }
  function wake() { if (!run) last = performance.now(); go(); }
  function start() {
    if (still.matches || copies.length) return; w.scrollLeft = 0; S.classList.add('is-run'); hold.hidden = false;
    [].slice.call(t.children).forEach(function (l) { var c = l.cloneNode(true); c.setAttribute('aria-hidden', 'true'); [].forEach.call(c.querySelectorAll('a'), function (a) { a.tabIndex = -1; }); [].forEach.call(c.querySelectorAll('img'), function (i) { i.alt = ''; }); t.appendChild(c); copies.push(c); }); size();
  }
  function stop() { copies.forEach(function (c) { c.remove(); }); copies = []; S.classList.remove('is-run'); hold.hidden = true; t.style.transform = ''; x = v = 0; }
  start(); still.addEventListener && still.addEventListener('change', function () { still.matches ? stop() : (start(), wake()); });
  var early = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { eager(); early.disconnect(); } }, { rootMargin: '500px 0px' }); early.observe(S);
  new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen) wake(); }).observe(w);
  addEventListener('resize', function () { var k = len ? x / len : 0; size(); x = k * len; put(); });

  w.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') over = true; }); w.addEventListener('pointerleave', function () { over = false; wake(); });
  t.addEventListener('focusin', function (e) { if (!e.target.matches(':focus-visible')) return; focus = true; if (!S.classList.contains('is-run')) return; w.scrollLeft = 0; var c = e.target.closest('li'), l = c.offsetLeft - t.children[0].offsetLeft; if (l < x || l + c.offsetWidth > x + w.clientWidth) { x = Math.max(0, l - 40); put(); } });
  t.addEventListener('focusout', function () { focus = false; wake(); });
  hold.addEventListener('click', function () { held = !held; S.classList.toggle('is-held', held); hold.querySelector('span').textContent = held ? 'Move the photographs' : 'Pause the photographs'; wake(); });

  /* a hand can move the wall too */
  w.addEventListener('pointerdown', function (e) { if (!S.classList.contains('is-run') || e.button) return; drag = { at: e.clientX, x: x, t: performance.now(), p: e.clientX }; moved = 0; });
  addEventListener('pointermove', function (e) { if (!drag) return; var d = e.clientX - drag.at; if (Math.abs(d) > moved) moved = Math.abs(d); if (moved < 6) return; var n = performance.now(); v = -(e.clientX - drag.p) / Math.max(8, n - drag.t) * 1000; drag.p = e.clientX; drag.t = n; x = drag.x - d; put(); });
  function drop() { if (!drag) return; drag = null; v = Math.max(-900, Math.min(900, v)); wake(); } addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  t.addEventListener('dragstart', function (e) { e.preventDefault(); });

  /* one photograph, larger */
  var at = 0, from = null;
  function show(i) { at = (i + A.length) % A.length; var a = A[at], m = box.querySelector('img'), i0 = a.querySelector('img'); m.src = a.getAttribute('href'); m.alt = i0.alt; m.width = i0.getAttribute('width'); m.height = i0.getAttribute('height'); box.querySelector('figcaption').textContent = a.parentNode.querySelector('figcaption').textContent; }
  t.addEventListener('click', function (e) { var a = e.target.closest('a'); if (!a) return; if (moved > 6) { e.preventDefault(); moved = 0; return; } if (e.ctrlKey || e.metaKey || e.shiftKey || !box.showModal) return; e.preventDefault(); from = a; show(+a.getAttribute('data-n')); box.showModal(); });
  box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (e.target === box || (b && b.hasAttribute('data-shut'))) box.close(); else if (b) show(at + +b.getAttribute('data-step')); });
  box.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
  box.addEventListener('close', function () { if (from) from.focus({ preventScroll: true }); wake(); });
})();
