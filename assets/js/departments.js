/* Departments: choose what you enjoy and meet the team. Without this file all eight are simply listed. */
(function () {
  var w = document.querySelector('[data-dn]'); if (!w) return;
  var tabs = [].slice.call(w.querySelectorAll('[role=tab]')), list = w.querySelector('[role=tablist]'), narrow = matchMedia('(max-width:760px)'), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var pane = function (t) { return document.getElementById(t.getAttribute('aria-controls')); };
  var go = function (n, by) {
    tabs.forEach(function (t, i) { var on = i === n; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; pane(t).hidden = !on; pane(t).classList.toggle('go', on && !!by); });
    if (by === 'key') tabs[n].focus({ preventScroll: true });
    if (by && narrow.matches) list.scrollTo({ left: tabs[n].parentNode.offsetLeft - 20, behavior: calm ? 'auto' : 'smooth' });
  };
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { if (t.getAttribute('aria-selected') !== 'true') go(i, 'click'); });
    t.addEventListener('keydown', function (e) { var k = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key]; if (k === undefined) return; e.preventDefault(); go((k + tabs.length) % tabs.length, 'key'); });
  });
  var turn = function () { list.setAttribute('aria-orientation', narrow.matches ? 'horizontal' : 'vertical'); }; turn(); narrow.addEventListener('change', turn);
  /* a finger drawn across the picture goes to the next team */
  var x = null, y = 0, st = w.querySelector('.dn-stage'), now = function () { return tabs.findIndex(function (t) { return t.tabIndex === 0; }); };
  st.addEventListener('touchstart', function (e) { x = e.touches[0].clientX; y = e.touches[0].clientY; }, { passive: true });
  st.addEventListener('touchend', function (e) { if (x === null) return; var dx = e.changedTouches[0].clientX - x, dy = e.changedTouches[0].clientY - y; x = null; if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) go((now() + (dx < 0 ? 1 : -1) + tabs.length) % tabs.length, 'swipe'); }, { passive: true });
  go(0);
})();
