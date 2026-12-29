/* King’s Crest Academy: a parent's question fills the ticket. */
(function () {
  var d = document, m = d.getElementById('q-msg'), B = [].slice.call(d.querySelectorAll('[data-kc]')), last = '';
  if (!m || !B.length) return;
  B.forEach(function (b) {
    b.addEventListener('click', function () {
      if (!m.value.trim() || m.value === last) { last = b.getAttribute('data-kc'); m.value = last; }
      else if (m.value.indexOf(b.getAttribute('data-kc')) < 0) m.value = (m.value.trim() + ' ' + b.getAttribute('data-kc')).slice(0, 800);
      B.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      m.dispatchEvent(new Event('input', { bubbles: true }));
      if (innerWidth < 761) d.querySelector('.kc-tk').scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
    });
  });
})();
