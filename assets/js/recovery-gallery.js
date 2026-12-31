/* The Thursday class gallery: a row of photographs that moves by itself, a little faster than
   the homepage's Home Churches strip, since there is no caption text to read as it passes.
   Same mechanism as assets/js/fellowship.js. Without this file, or with less motion preferred,
   it is a row to scroll by hand. */
(function () {
  var S = document.querySelector('[data-rhg]'); if (!S) return;
  var w = S.querySelector('.rhg-w'), t = S.querySelector('.rhg-t'), hold = S.querySelector('[data-hold]');
  var still = matchMedia('(prefers-reduced-motion:reduce)'), x = 0, v = 0, len = 0, last = 0, seen = false, run = 0, over = false, focus = false, held = false, drag = null, moved = 0, copies = [];

  function size() { var f = t.children[0], c = copies[0]; if (c) len = c.offsetLeft - f.offsetLeft; }
  function put() { if (len) x = ((x % len) + len) % len; t.style.transform = 'translate3d(' + (-x).toFixed(2) + 'px,0,0)'; }
  function step(now) {
    run = 0; var dt = Math.min(64, now - last) / 1000; last = now;
    var want = drag || over || focus || held ? 0 : Math.max(40, Math.min(74, innerWidth * .05));
    if (!drag) { v += (want - v) * Math.min(1, dt * 4.5); if (Math.abs(v) < .2 && !want) v = 0; x += v * dt; put(); }
    if (seen && (v || want || drag)) go();
  }
  function go() { if (!run && !still.matches && seen) { run = requestAnimationFrame(step); } }
  function wake() { if (!run) last = performance.now(); go(); }
  function start() {
    if (still.matches || copies.length) return; S.classList.add('is-run'); hold.hidden = false;
    [].slice.call(t.children).forEach(function (l) { var c = l.cloneNode(true); c.setAttribute('aria-hidden', 'true'); [].forEach.call(c.querySelectorAll('img'), function (i) { i.alt = ''; }); t.appendChild(c); copies.push(c); }); size();
  }
  function stop() { copies.forEach(function (c) { c.remove(); }); copies = []; S.classList.remove('is-run'); hold.hidden = true; t.style.transform = ''; x = v = 0; }
  start(); still.addEventListener && still.addEventListener('change', function () { still.matches ? stop() : (start(), wake()); });
  new IntersectionObserver(function (e) { seen = e[0].isIntersecting; if (seen) wake(); }).observe(w);
  addEventListener('resize', function () { var k = len ? x / len : 0; size(); x = k * len; put(); });

  w.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') over = true; }); w.addEventListener('pointerleave', function () { over = false; wake(); });
  w.addEventListener('focusin', function () { focus = true; }); w.addEventListener('focusout', function () { focus = false; wake(); });
  hold.addEventListener('click', function () { held = !held; S.classList.toggle('is-held', held); hold.querySelector('span').textContent = held ? 'Move the photographs' : 'Pause the photographs'; wake(); });

  w.addEventListener('pointerdown', function (e) { if (!S.classList.contains('is-run') || e.button) return; drag = { at: e.clientX, x: x, t: performance.now(), p: e.clientX }; moved = 0; });
  addEventListener('pointermove', function (e) { if (!drag) return; var d = e.clientX - drag.at; if (Math.abs(d) > moved) moved = Math.abs(d); if (moved < 6) return; var n = performance.now(); v = -(e.clientX - drag.p) / Math.max(8, n - drag.t) * 1000; drag.p = e.clientX; drag.t = n; x = drag.x - d; put(); });
  function drop() { if (!drag) return; drag = null; v = Math.max(-900, Math.min(900, v)); wake(); } addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  t.addEventListener('dragstart', function (e) { e.preventDefault(); });
})();
