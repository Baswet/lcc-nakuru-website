/* studio sections: reveal once, and light the emblem part that matches the mission line being read */
(function () {
  var d = document, all = [].slice, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
  var secs = all.call(d.querySelectorAll('[data-in]'));
  if (still || !('IntersectionObserver' in window)) secs.forEach(function (s) { s.classList.add('in'); });
  else {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -28% 0px' });
    secs.forEach(function (s) { io.observe(s); });
  }
  var an = d.querySelector('[data-an]');
  if (!an) return;
  var rows = all.call(an.querySelectorAll('[data-for]')), held = null, tick = 0;
  function set(li) { rows.forEach(function (r) { r.classList.toggle('on', r === li); }); if (li) an.setAttribute('data-at', li.getAttribute('data-for')); else an.removeAttribute('data-at'); }
  function read() {
    tick = 0; if (held) return;
    var b = an.getBoundingClientRect(), h = innerHeight;
    if (b.bottom < h * .3 || b.top > h * .55) return set(null);           // whole emblem while the section arrives and leaves
    var at = Math.min(2, Math.max(0, Math.floor((h * .55 - b.top) / b.height * 3.4)));
    set(rows[at]);
  }
  rows.forEach(function (r) { r.addEventListener('mouseenter', function () { held = r; set(r); }); r.addEventListener('mouseleave', function () { held = null; read(); }); });
  addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(read); }, { passive: true });
  read();
})();
