/* Inside the preview: clicking a word or picture opens it in the editor beside it. Nothing here runs on the public website. */
(function () {
  var d = document, me = d.currentScript, up = window.parent; if (up === window) return;
  if (me && me.hasAttribute('data-form')) { addEventListener('load', function () { var f = d.querySelector('main form'), g = f && f.closest('dialog'); if (g) { g.show(); } if (f) scrollTo(0, f.getBoundingClientRect().top + scrollY - 130); }); d.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true); return; }
  var send = function (o) { up.postMessage(o, location.origin); };
  d.addEventListener('click', function (e) { var i = e.target.closest('[data-mci]'), s = e.target.closest('[data-mcs]'), a = e.target.closest('a[href],button,summary'); if (a) { e.preventDefault(); } if (s || i) { e.preventDefault(); e.stopPropagation(); send({ mc: 'pick', s: s ? s.getAttribute('data-mcs') : 'footer', k: i ? i.getAttribute('data-mci').split(' ') : [] }); } }, true);
  d.addEventListener('submit', function (e) { e.preventDefault(); e.stopImmediatePropagation(); }, true);
  addEventListener('load', function () { send({ mc: 'ready' }); });
})();
