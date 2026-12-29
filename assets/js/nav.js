/* The menu: hover, click, keyboard and touch. Markup: tools/nav.py. Without JavaScript every link still shows. */
(function () {
  'use strict';
  var d = document, nv = d.getElementById('site-nav'), btn = d.querySelector('.menu-toggle'), head = d.querySelector('.site-header');
  if (!nv || !btn) return;
  var win = nv.querySelector('.nv-win'), whole = nv.querySelector('.nv-pic'), size = (d.getElementById('nv-more') || nv).querySelector('.nv-l'), has = [].slice.call(nv.querySelectorAll('.nv-has')), base = nv.getAttribute('data-pic');
  var wide = window.matchMedia('(min-width:1100px)'), fine = window.matchMedia('(hover:hover) and (pointer:fine)');
  var now = null, timer = 0, shown = '';
  [].forEach.call(nv.querySelectorAll('.nv-t,.nv-l'), function (u) { [].forEach.call(u.children, function (li, i) { li.style.setProperty('--n', i); }); });
  var scrim = d.createElement('div'); scrim.className = 'nv-scrim'; d.body.appendChild(scrim);

  /* the photo window */
  var show = function (src, pos) {
    if (!src || src === shown) return;
    shown = src;
    var im = new Image(); im.alt = ''; im.decoding = 'async'; im.style.objectPosition = pos || '50% 50%';
    im.onload = function () { if (shown !== src) return; win.appendChild(im); while (win.children.length > 2) win.removeChild(win.firstChild);
      var c = im.cloneNode(); c.style.objectPosition = ''; whole.appendChild(c); while (whole.children.length > 1) whole.removeChild(whole.firstChild); };
    im.src = src;
  };
  var at = function (a) {
    if (!a || !a.getAttribute('data-pic')) return;
    var l = a.closest('.nv-l'), was = l.querySelector('.at');
    if (was && was !== a) was.classList.remove('at');
    a.classList.add('at'); show(a.getAttribute('data-pic'), a.getAttribute('data-pos'));
  };
  /* every panel has the size of the one that holds Departments, measured from its list, and hangs from the middle of its item, never past the edge of the window */
  var fit = function (li) {
    var l = size, i = li.getBoundingClientRect(), h = head.getBoundingClientRect(), pic = parseFloat(getComputedStyle(nv).getPropertyValue('--pic')) || 148;
    var w = Math.max(l.offsetWidth + pic + 52, 330), t = Math.max(l.offsetHeight + 36, 156), max = d.documentElement.clientWidth - w - 16;
    nv.style.setProperty('--sw', w + 'px'); nv.style.setProperty('--sh', t + 'px');
    nv.style.setProperty('--sx', Math.max(16, Math.min(i.left + i.width / 2 - w / 2, max)) - h.left + 'px');
  };
  var key = function (li) { return li.querySelector('.nv-b'); };

  var shut = function (focus) {
    clearTimeout(timer);
    if (!now) return;
    var li = now; now = null;
    li.classList.remove('open'); key(li).setAttribute('aria-expanded', 'false');
    nv.classList.remove('on', 'deep'); scrim.classList.remove('on'); d.body.classList.remove('nv-open');
    if (!wide.matches) { li.querySelector('a.nv-a') && li.querySelector('a.nv-a').setAttribute('aria-expanded', 'false'); show(base); }
    if (focus) (wide.matches ? key(li) : li.querySelector('.nv-a')).focus();
  };
  var open = function (li) {
    clearTimeout(timer);
    if (now === li) return;
    if (now) { now.classList.remove('open'); key(now).setAttribute('aria-expanded', 'false'); }
    now = li; nv.setAttribute('data-shape', li.getAttribute('data-shape'));
    li.classList.add('open'); key(li).setAttribute('aria-expanded', 'true');
    at(li.querySelector('.nv-l a[aria-current][data-pic]') || li.querySelector('.nv-l a[data-pic]'));
    if (wide.matches) { fit(li); nv.classList.add('on'); scrim.classList.add('on'); d.body.classList.add('nv-open'); }
    else { nv.classList.add('deep'); li.querySelector('.nv-p').scrollTop = 0; setTimeout(function () { if (now === li) li.querySelector('.nv-back').focus({ preventScroll: true }); }, 60); }
  };

  has.forEach(function (li) {
    key(li).addEventListener('click', function () {
      if (!wide.matches) return open(li);
      if (now === li && !li.hoverOpen) shut(); else { li.hoverOpen = false; open(li); }
    });
    var a = li.querySelector('a.nv-a');
    if (a) a.addEventListener('click', function (e) { if (!wide.matches) { e.preventDefault(); open(li); } });
    li.querySelector('.nv-back').addEventListener('click', function () { shut(true); });
    li.querySelector('.nv-l').addEventListener('pointerover', function (e) { if (wide.matches) at(e.target.closest('a')); });
    li.querySelector('.nv-l').addEventListener('focusin', function (e) { at(e.target.closest('a')); });
  });
  /* on a computer: open after a short, deliberate pause; forgive a wandering pointer */
  [].forEach.call(nv.querySelectorAll('.nv-i'), function (li) {
    li.addEventListener('pointerenter', function (e) {
      if (!wide.matches || e.pointerType !== 'mouse' || !fine.matches) return;
      clearTimeout(timer);
      if (li.classList.contains('nv-has')) timer = setTimeout(function () { if (now !== li) { li.hoverOpen = true; setTimeout(function () { li.hoverOpen = false; }, 500); open(li); } }, now ? 160 : 220);
      else if (now) timer = setTimeout(shut, 260);
    });
  });
  var leave = function (e) { if (wide.matches && e.pointerType === 'mouse' && now) { clearTimeout(timer); timer = setTimeout(shut, 380); } };
  head.addEventListener('pointerleave', leave);
  nv.querySelector('.nv-stage').addEventListener('pointerenter', function () { if (wide.matches && now) clearTimeout(timer); });
  head.addEventListener('pointermove', function (e) { if (now && wide.matches && (e.target.closest('.nv-p') || e.target.closest('.nv-stage'))) clearTimeout(timer); });
  scrim.addEventListener('click', function () { shut(); });
  nv.addEventListener('focusout', function (e) { if (wide.matches && now && e.relatedTarget && !now.contains(e.relatedTarget)) shut(); });

  /* on a phone */
  var close = function (focus) {
    if (!nv.classList.contains('open')) return;
    shut(); nv.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.textContent = 'Menu'; d.body.classList.remove('menu-open');
    if (focus) btn.focus();
  };
  btn.addEventListener('click', function () {
    if (btn.getAttribute('aria-expanded') === 'true') return close(true);
    nv.style.setProperty('--top', Math.round(head.getBoundingClientRect().bottom + 8) + 'px');
    show(base);
    nv.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); btn.textContent = 'Close'; d.body.classList.add('menu-open');
  });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (now) { e.preventDefault(); return shut(true); } return close(true); }
    if (now && wide.matches && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
      var l = [].slice.call(now.querySelectorAll('.nv-l li:not(.nv-first) a')), i = l.indexOf(d.activeElement);
      if (!now.contains(d.activeElement)) return;
      e.preventDefault(); l[(i + (e.key === 'ArrowDown' ? 1 : -1) + l.length) % l.length].focus();
    }
    if (e.key === 'Tab' && nv.classList.contains('open')) {
      var f = [btn].concat([].slice.call(nv.querySelectorAll('a,button')).filter(function (x) { return x.getClientRects().length && getComputedStyle(x).visibility === 'visible'; }));
      var k = f.indexOf(d.activeElement);
      if (e.shiftKey && k <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && k === f.length - 1) { e.preventDefault(); f[0].focus(); }
    }
  });
  nv.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a && !e.defaultPrevented) { shut(); close(false); } });
  var reset = function () { shut(); close(false); };
  if (wide.addEventListener) wide.addEventListener('change', reset);
  window.addEventListener('pageshow', function (e) { if (e.persisted) reset(); });
})();
