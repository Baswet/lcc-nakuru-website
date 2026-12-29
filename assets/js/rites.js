/* Coming of Age: a film loads only when somebody asks for it, starts at its moment and stops when that moment ends. */
(function () {
  var d = document;
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-rt]');
    if (!b) return;
    var box = b.closest('[data-rt-frame]') || b.closest('section').querySelector('[data-rt-frame]'), old = box.querySelector('iframe,svg,img'), f = d.createElement('iframe');
    [].forEach.call(d.querySelectorAll('.rt iframe'), function (x) { if (x !== old && x.__was) x.replaceWith(x.__was); });
    f.__was = old.__was || old;
    f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-rt') + '?autoplay=1&rel=0&start=' + b.getAttribute('data-s') + '&end=' + b.getAttribute('data-e');
    f.title = b.querySelector('b').textContent + ', ' + b.querySelector('small').textContent;
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.tabIndex = 0;
    old.replaceWith(f); f.focus({ preventScroll: true });
    [].forEach.call(d.querySelectorAll('[data-rt]'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    if (innerWidth < 761) box.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  });
})();
