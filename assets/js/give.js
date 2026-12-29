/* Give: choose a way to give, copy a number, and two quiet arrivals. The page is complete without this file. */
(function () {
  var d = document, w = d.querySelector('[data-gp]'); if (!w) return;
  var list = w.querySelector('.gp-tabs'), tabs = [].slice.call(list.querySelectorAll('[role=tab]')), panels = tabs.map(function (t) { return d.getElementById(t.getAttribute('aria-controls')); });
  var go = function (n, by) {
    list.style.setProperty('--n', n);
    tabs.forEach(function (t, i) { var on = i === n; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; panels[i].hidden = !on; panels[i].classList.toggle('go', on && !!by); });
    if (by === 'key') tabs[n].focus();
  };
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { go(i, 'click'); });
    t.addEventListener('keydown', function (ev) { var k = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: tabs.length - 1 }[ev.key]; if (k === undefined) return; ev.preventDefault(); go((k + tabs.length) % tabs.length, 'key'); });
  });
  /* an address may name a way to give, or a part inside one, such as #child-of-destiny in M-Pesa */
  var hash = function () { var x = location.hash.length > 1 && d.getElementById(location.hash.slice(1)), i = x ? panels.findIndex(function (p) { return p.contains(x); }) : -1; if (i >= 0) { go(i); (x === panels[i] ? w : x).scrollIntoView(); } return i; };
  if (hash() < 0) go(0); addEventListener('hashchange', hash);
  d.addEventListener('click', function (ev) { var a = ev.target.closest && ev.target.closest('a[href^="#"]'); if (a && a.hash === location.hash) setTimeout(hash); });

  d.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-gcopy]'); if (!b) return;
    var v = b.getAttribute('data-gcopy'), s = b.closest('[role=tabpanel],.gd').querySelector('.gp-said');
    var say = function (t) { s.textContent = t; clearTimeout(s._t); s._t = setTimeout(function () { s.textContent = ''; }, 4000); };
    var ok = function () { say(/account/i.test(b.textContent) ? 'Account copied.' : /paybill/i.test(b.textContent) ? 'PayBill copied.' : 'Number copied.'); };
    var old = function () { var t = d.createElement('textarea'); t.value = v; t.style.cssText = 'position:fixed;opacity:0'; d.body.appendChild(t); t.select(); var y = false; try { y = d.execCommand('copy'); } catch (x) { } t.remove(); b.focus(); if (y) ok(); else say('Press and hold the number to copy it.'); };
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(v).then(ok, old); else old();
  });

  if (window.IntersectionObserver && !matchMedia('(prefers-reduced-motion:reduce)').matches) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.remove('wait'); io.unobserve(x.target); } }); }, { threshold: .15 });
    [].forEach.call(d.querySelectorAll('.gp-safe,.gp-hope'), function (x) { if (x.getBoundingClientRect().top > innerHeight) { x.classList.add('wait'); io.observe(x); } });
  }
})();
