/* Give: copy a number, and open the page at the way to give that an address names. The page is complete without this file. */
(function () {
  var d = document, w = d.querySelector('[data-gp]'); if (!w) return;
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-gcopy]'); if (!b) return;
    var v = b.getAttribute('data-gcopy'), s = (b.closest('.gp-mp') || b.closest('section')).querySelector('.gp-said');
    var say = function (t) { s.textContent = t; clearTimeout(s._t); s._t = setTimeout(function () { s.textContent = ''; b.classList.remove('ok'); }, 4000); };
    var ok = function () { b.classList.add('ok'); say((/account/i.test(b.textContent) ? 'Account copied: ' : 'Number copied: ') + v); };
    var old = function () { var t = d.createElement('textarea'); t.value = v; t.style.cssText = 'position:fixed;opacity:0'; d.body.appendChild(t); t.select(); var y = false; try { y = d.execCommand('copy'); } catch (x) { } t.remove(); b.focus(); if (y) ok(); else say('Press and hold the number to copy it.'); };
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(v).then(ok, old); else old();
  });
})();
