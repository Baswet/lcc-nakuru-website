/* News & gallery: hang the chosen album, and keep the playing strip moving only while it can be seen. Everything is still there without this file. */
(function () {
  'use strict';
  var d = document, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };

  /* Gallery: each group of pictures is a finished block, twelve columns wide */
  var wall = d.querySelector('[data-jr]');
  if (wall) {
    var pics = all('.jr-i', wall), more = d.querySelector('.jr-more'), name = d.querySelector('[data-album-name]'), album = 'all', open = false;
    var BLOCK = { 1: 'L', 2: 'LL', 3: 'MMM', 4: 'LWSS', 5: 'LSSSS' };
    var plan = function (n) {
      if (n === 27) return 'LTSS' + 'LSSSS' + 'MMM' + 'TLSS' + 'LSSSS' + 'MMM' + 'MMM';
      if (n === 12) return 'LTSS' + 'LSSSS' + 'MMM';
      var s = ''; while (n > 5) { s += n === 6 ? 'MMM' : 'LSSSS'; n -= n === 6 ? 3 : 5; } return s + (BLOCK[n] || '');
    };
    var hang = function (fresh) {
      var on = pics.filter(function (p) { var ok = album === 'all' || p.getAttribute('data-album') === album; p.toggleAttribute('data-out', !ok); return ok; });
      var short = album === 'all' && !open, shown = on.filter(function (p) { return !short || !p.hasAttribute('data-late'); }), P = plan(on.length), half = 0;
      pics.forEach(function (p) { p.hidden = shown.indexOf(p) < 0; p.classList.remove('L', 'T', 'M', 'W', 'S', 'Z'); });
      on.forEach(function (p, i) { p.classList.add(P[i] || 'S'); });
      shown.forEach(function (p, i) { p.style.setProperty('--n', i); if (!p.classList.contains('L')) half++; });
      if (half % 2) shown[shown.length - 1].classList.add('Z');
      more.hidden = !short || shown.length === on.length;
      if (fresh) { wall.classList.remove('is-new'); void wall.offsetWidth; wall.classList.add('is-new'); }
    };
    hang();
    more.firstChild.addEventListener('click', function () { var next = pics.filter(function (p) { return p.hidden; })[0]; open = true; hang(true); if (next) next.focus({ preventScroll: true }); });
    all('[data-album-btn]').forEach(function (b, _, bs) {
      b.addEventListener('click', function () {
        if (b.getAttribute('aria-pressed') === 'true') return;
        bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: still ? 'auto' : 'smooth' });
        wall.classList.add('is-off'); name.classList.add('is-off');
        setTimeout(function () { album = b.getAttribute('data-album-btn'); hang(true); name.textContent = b.firstChild.textContent; wall.classList.remove('is-off'); name.classList.remove('is-off'); }, still ? 0 : 160);
      });
    });
  }

  /* The playing strip */
  var ps = d.querySelector('[data-ps]');
  if (!ps || still || !('IntersectionObserver' in window)) return;
  var stop = ps.querySelector('[data-ps-stop]'), near = false;
  all('.ps-row', ps).forEach(function (row) {
    var track = row.firstElementChild, copy = d.createElement('div');
    copy.className = 'ps-copy'; copy.setAttribute('aria-hidden', 'true');
    [].slice.call(track.children).forEach(function (t) { var c = t.cloneNode(true); c.tabIndex = -1; copy.appendChild(c); });
    track.appendChild(copy); row.classList.add('is-on');
    row.addEventListener('focusout', function () { row.scrollLeft = 0; });
  });
  var play = function (v) {
    if (!v.src) { v.muted = true; v.src = v.getAttribute('data-src'); v.addEventListener('playing', function () { v.classList.add('is-live'); }, { once: true }); }
    var p = v.play(); if (p) p.catch(function () { /* the still picture stays */ });
  };
  var films = all('video', ps), go = function (v) { if (v._on && near && !ps.classList.contains('is-still')) play(v); else if (v.src) v.pause(); };
  var eye = new IntersectionObserver(function (en) { en.forEach(function (x) { x.target._on = x.isIntersecting; go(x.target); }); });
  new IntersectionObserver(function (en) {
    near = en[0].isIntersecting; ps.classList.toggle('is-far', !near);
    films.forEach(function (v) { if (near) eye.observe(v); go(v); });
  }, { rootMargin: '120px 0px' }).observe(ps);
  stop.hidden = false;
  stop.addEventListener('click', function () {
    var off = ps.classList.toggle('is-still'); stop.setAttribute('aria-pressed', String(off)); stop.lastElementChild.textContent = off ? 'Play' : 'Pause'; films.forEach(go);
  });
})();
