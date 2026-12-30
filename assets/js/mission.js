/* Homepage mission and Partner with us: the line draws once as it comes into view, and the giving details can be copied. */
(function () {
  var d = document, P = d.querySelector('.pw'); if (!P) return; var say = P.querySelector('.pw-say');
  P.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-pw]'); if (!b) return; var v = b.getAttribute('data-pw'), o = b.getAttribute('data-o') || b.textContent; b.setAttribute('data-o', o);
    var tell = function (t, y) { b.textContent = t; say.textContent = t; b.classList.toggle('done', y); clearTimeout(b._t); b._t = setTimeout(function () { b.textContent = o; b.classList.remove('done'); say.textContent = ''; }, 3200); };
    var ok = function () { tell(b.getAttribute('data-ok'), true); };
    var old = function () { var t = d.createElement('textarea'), y = false; t.value = v; t.style.cssText = 'position:fixed;opacity:0'; d.body.appendChild(t); t.select(); try { y = d.execCommand('copy'); } catch (x) { } t.remove(); b.focus(); if (y) ok(); else tell('Press and hold to copy', false); };
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(v).then(ok, old); else old();
  });
  if (!window.IntersectionObserver || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.remove('wait'); io.unobserve(x.target); } }); }, { threshold: .25 });
  [].forEach.call(d.querySelectorAll('.mi,.pw'), function (x) { if (x.getBoundingClientRect().top > innerHeight) { x.classList.add('wait'); io.observe(x); } });
})();
