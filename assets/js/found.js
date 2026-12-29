/* Our story, the emblem verse and the leadership page. Every section reads in full without this file. */
(function () {
  var d = document, all = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var pick = function (list, i) { list.forEach(function (x, n) { x.classList.toggle('on', n === i); }); };
  var press = function (list, i) { list.forEach(function (x, n) { x.setAttribute('aria-pressed', n === i); }); };

  /* reveal once */
  var secs = all('[data-fin]');
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion:reduce)').matches) secs.forEach(function (s) { s.classList.add('in'); });
  else { var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -20% 0px' }); secs.forEach(function (s) { io.observe(s); }); }

  /* history: the chosen year becomes the giant figure */
  all('[data-fh]').forEach(function (r) {
    var b = all('.fh-eras button', r), li = all('.fh-eras li', r), big = all('.fh-big span', r);
    b.forEach(function (x, i) { x.addEventListener('click', function () { pick(li, i); pick(big, i); press(b, i); }); });
  });

  /* four components: the dial always turns forward */
  all('[data-ff]').forEach(function (r) {
    var ch = all('.ff-ch', r), w = all('[data-ff-w]', r), b = all('.ff-dial button', r), at = 0, turn = 0, wide = matchMedia('(min-width:761px)');
    var go = function (i) { turn += (i - at + 4) % 4; at = i; r.style.setProperty('--at', turn); pick(ch, i); pick(w, i); press(b, i); };
    r.addEventListener('click', function (ev) {
      var t = ev.target.closest('[data-ff-to]'); if (!t || !wide.matches) return;
      ev.preventDefault(); var i = +t.getAttribute('data-ff-to'); go(i);
      if (t.tagName === 'A') b[i].focus({ preventScroll: true });
    });
    var h = ch.map(function (c) { return c.id; }).indexOf(location.hash.slice(1)); if (h > 0) go(h);
  });

  /* the verse: a phrase chooses the work it points to */
  all('[data-fl-root]').forEach(function (r) {
    var a = all('[data-fl]', r), li = all('.fl-work li', r), go = function (i) { pick(a, i); pick(li, i); a.forEach(function (x, n) { n === i ? x.setAttribute('aria-current', 'true') : x.removeAttribute('aria-current'); }); };
    a.forEach(function (x, i) {
      x.addEventListener('click', function (ev) {
        ev.preventDefault(); go(i);
        var q = li[i].getBoundingClientRect(); if (q.top > innerHeight * .8) li[i].scrollIntoView({ block: 'end', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
      });
      x.addEventListener('focus', function () { if (x.matches(':focus-visible')) go(i); });
      if (matchMedia('(hover:hover)').matches) x.addEventListener('mouseenter', function () { go(i); });
    });
    go(0);
  });

  /* preaching: one voice at a time; an address such as #mary-maina opens that voice */
  all('[data-pw]').forEach(function (r) {
    var one = all('.pw-one', r), b = all('h3 button', r);
    var go = function (i) { pick(one, i); b.forEach(function (x, n) { x.setAttribute('aria-expanded', n === i); }); };
    b.forEach(function (x, i) { x.addEventListener('click', function () { go(i); }); });
    var hash = function () { var i = one.map(function (o) { return o.id; }).indexOf(location.hash.slice(1)); if (i >= 0) { go(i); one[i].scrollIntoView(); } };
    hash(); addEventListener('hashchange', hash);
  });

  /* departments: the name you point at shows in the window; on a touch screen the first tap shows it and the second opens it */
  all('[data-dp-root]').forEach(function (r) {
    var a = all('[data-dp]', r), w = all('.dp-win li', r), go = function (i) { pick(a, i); pick(w, i); };
    a.forEach(function (x, i) {
      var touch = false;
      x.addEventListener('pointerdown', function (ev) { touch = ev.pointerType === 'touch' && !x.classList.contains('on'); });
      x.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') go(i); });
      x.addEventListener('focus', function () { if (x.matches(':focus-visible')) go(i); });
      x.addEventListener('click', function (ev) { if (touch) { ev.preventDefault(); touch = false; go(i); } });
    });
  });
})();
