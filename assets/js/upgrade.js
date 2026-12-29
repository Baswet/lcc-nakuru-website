/* Child of Destiny, Books and the 2027 calendar. Every page works without this file. */
(function () {
  var d = document, all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };
  /* finished dates leave the calendar without a rebuild */
  var n = new Date(), today = n.getFullYear() + '-' + ('0' + (n.getMonth() + 1)).slice(-2) + '-' + ('0' + n.getDate()).slice(-2);
  all('.yr [data-until]').forEach(function (l) { l.hidden = l.getAttribute('data-until') < today; });
  /* underline drawn once */
  var v = d.querySelector('.cx-verse');
  if (v && 'IntersectionObserver' in window) { v.setAttribute('data-up', ''); var o = new IntersectionObserver(function (x) { if (x[0].isIntersecting) { v.classList.add('is-seen'); o.disconnect(); } }, { threshold: .4 }); o.observe(v); }
  /* copy */
  all('[data-copy]').forEach(function (b) {
    if (!navigator.clipboard) return;
    b.hidden = false; var t = b.firstChild, s = d.querySelector('[data-copied]'), w;
    b.addEventListener('click', function () {
      navigator.clipboard.writeText(b.getAttribute('data-copy')).then(function () {
        t.nodeValue = 'Copied'; b.classList.add('is-done'); if (s) s.textContent = b.getAttribute('data-copy') + ' copied';
        clearTimeout(w); w = setTimeout(function () { t.nodeValue = 'Copy'; b.classList.remove('is-done'); if (s) s.textContent = ''; }, 2500);
      }, function () { if (s) s.textContent = 'Copy did not work. Please write the number down.'; });
    });
  });
  /* one book open at a time */
  var L = d.querySelector('[data-books]'); if (!L) return;
  var items = all(':scope > li', L), wide = matchMedia('(min-width:761px)');
  function show(li, may) {
    var shut = may && !wide.matches && li.classList.contains('is-open');
    items.forEach(function (i) { var on = i === li && !shut; i.classList.toggle('is-open', on); i.querySelector('button').setAttribute('aria-expanded', on); });
  }
  items.forEach(function (li) { li.querySelector('button').addEventListener('click', function () { show(li, true); if (!wide.matches) { var t = li.getBoundingClientRect().top; if (t < 70) scrollBy(0, t - 80); } }); });
  function hash() { var li = items.filter(function (i) { return '#' + i.id === location.hash; })[0]; if (li) { show(li); if (!wide.matches) li.scrollIntoView(); } return li; }
  if (!hash()) show(items[0]);
  addEventListener('hashchange', hash);
  all('.bx-table a').forEach(function (a) { a.addEventListener('click', function (e) {
    var li = d.getElementById(a.getAttribute('href').slice(1)); if (!li) return;
    e.preventDefault(); show(li); history.replaceState(null, '', a.getAttribute('href'));
    (wide.matches ? L : li).scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    li.querySelector('button').focus({ preventScroll: true });
  }); });
  all('[data-book]').forEach(function (a) { a.addEventListener('click', function () { var s = d.getElementById('k-book'); s.value = a.getAttribute('data-book'); s.dispatchEvent(new Event('change', { bubbles: true })); }); });
})();
