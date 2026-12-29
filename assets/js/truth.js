/* Truth TV: choose a programme on the monitors; the big screen cuts between real frames until you play */
(function () {
  var d = document, nav = d.querySelector('.tt-tabs'); if (!nav) return;
  var T = [].slice.call(nav.querySelectorAll('a')), S = T.map(function (a) { return d.querySelector(a.getAttribute('href')); });
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, run = !still, seen = false, at = 0, n = 0;
  var I = { pause: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1h4v14H3zM9 1h4v14H9z"/></svg>', play: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 1l11 7-11 7z"/></svg>' };
  nav.setAttribute('role', 'tablist');
  var B = S.map(function (s, i) {
    s.setAttribute('role', 'tabpanel'); s.setAttribute('aria-labelledby', 'tab-' + i);
    var b = d.createElement('button'); b.type = 'button'; b.className = 'tt-stop'; s.querySelector('.frame').appendChild(b);
    b.addEventListener('click', function () { run = !run; label(); }); return b;
  });
  function label() { B.forEach(function (b) { b.innerHTML = run ? I.pause : I.play; b.setAttribute('aria-label', run ? 'Stop the moving pictures' : 'Start the moving pictures'); }); }
  function stopFilm(s) { var f = s.querySelector('iframe'); if (f) { if (f.__play) f.replaceWith(f.__play); else f.remove(); } }
  function pick(i, focus) {
    if (i !== at) stopFilm(S[at]);
    at = i; n = 0;
    T.forEach(function (t, k) { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; S[k].hidden = k !== i; });
    show(0); if (focus) T[i].focus({ preventScroll: true });
    if (nav.scrollWidth > nav.clientWidth) nav.scrollTo({ left: T[i].offsetLeft - 20, behavior: still ? 'auto' : 'smooth' });
  }
  function show(k) { [].forEach.call(S[at].querySelectorAll('.frame img'), function (m, j) { m.classList.toggle('on', j === k); }); }
  T.forEach(function (t, i) {
    t.setAttribute('role', 'tab'); t.id = 'tab-' + i; t.setAttribute('aria-controls', S[i].id);
    t.addEventListener('click', function (ev) { ev.preventDefault(); pick(i); });
    t.addEventListener('keydown', function (ev) {
      var k = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: T.length - 1 }[ev.key];
      if (ev.key === ' ') { ev.preventDefault(); pick(i); } else if (k !== undefined) { ev.preventDefault(); pick((k + T.length) % T.length, 1); }
    });
  });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (x) { seen = x[0].isIntersecting; }, { threshold: .3 }).observe(d.querySelector('.tt-shows'));
  setInterval(function () { if (run && seen && !d.hidden && !S[at].querySelector('iframe')) show(n = (n + 1) % 3); }, 2600);
  label(); var h = T.findIndex(function (t) { return t.getAttribute('href') === location.hash; }); pick(h < 0 ? 0 : h);
})();
