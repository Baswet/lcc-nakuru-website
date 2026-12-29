/* Child of Destiny: the photographs of the day become a directed slideshow. Without this file they are a strip that scrolls sideways. */
(function () {
  var d = document, box = d.querySelector('[data-lens]'); if (!box) return;
  var list = box.querySelector('ol'), S = [].slice.call(list.children), n = S.length, at = 0, timer, seen = false, still = matchMedia('(prefers-reduced-motion:reduce)').matches, run = !still;
  function el(t, c, h) { var x = d.createElement(t); if (c) x.className = c; if (h) x.innerHTML = h; return x; }
  function btn(c, label, h) { var b = el('button', c, h); b.type = 'button'; b.setAttribute('aria-label', label); return b; }
  var arrow = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>';
  box.classList.add('is-on'); list.removeAttribute('tabindex');
  box.setAttribute('role', 'group'); box.setAttribute('aria-roledescription', 'slideshow'); box.setAttribute('aria-label', 'Photographs from the day');
  var peek = btn('cd-peek', 'Next photograph', '<img alt=""><span aria-hidden="true">Next</span>'), pi = peek.firstChild, ui = el('div', 'cd-ui'),
    num = el('p', 'cd-no', '<b></b><span></span>'), cap = el('p', 'cd-cap'), prev = btn('cd-p', 'Previous photograph', arrow), next = btn('cd-n', 'Next photograph', arrow),
    hold = btn('cd-h', 'Pause the slideshow', '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="a" d="M8 5v14M16 5v14"/><path class="b" d="M8 5l11 7-11 7z"/></svg>'), dots = el('div', 'cd-dots');
  cap.setAttribute('aria-live', 'polite');
  var D = S.map(function (s, i) { var b = btn('', 'Photograph ' + (i + 1) + ' of ' + n, '<img alt="" src="' + s.querySelector('img').src.replace('-1500', '-800') + '" loading="lazy">'); b.addEventListener('click', function () { stop(); go(i); }); dots.appendChild(b); return b; });
  ui.appendChild(num); ui.appendChild(cap); var c = el('div', 'cd-c'); c.appendChild(prev); c.appendChild(hold); c.appendChild(next); ui.appendChild(c);
  box.appendChild(peek); box.appendChild(ui); box.appendChild(dots);
  function go(i, first) {
    var was = at; at = (i + n) % n;
    S.forEach(function (s, k) { s.className = k === at ? 'is-now' + (first ? ' is-first' : '') : k === was ? 'is-was' : ''; s.setAttribute('aria-hidden', k !== at); });
    D.forEach(function (b, k) { if (k === at) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    pi.src = S[(at + 1) % n].querySelector('img').src.replace('-1500', '-800');
    num.firstChild.textContent = at + 1; num.lastChild.textContent = 'of ' + n; cap.textContent = S[at].querySelector('figcaption').textContent;
    var b = D[at]; dots.scrollTo({ left: b.offsetLeft - (dots.clientWidth - b.offsetWidth) / 2, behavior: still || first ? 'auto' : 'smooth' }); play();
  }
  function play() { clearTimeout(timer); cap.setAttribute('aria-live', run ? 'off' : 'polite'); box.classList.toggle('is-paused', !run); hold.setAttribute('aria-label', run ? 'Pause the slideshow' : 'Play the slideshow'); if (run && seen && !d.hidden) timer = setTimeout(function () { go(at + 1); }, 6000); }
  function stop() { run = false; }
  prev.addEventListener('click', function () { stop(); go(at - 1); }); next.addEventListener('click', function () { stop(); go(at + 1); }); peek.addEventListener('click', function () { stop(); go(at + 1); });
  hold.addEventListener('click', function () { run = !run; if (run) go(at + 1); else play(); });
  box.addEventListener('keydown', function (ev) { var k = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0; if (k) { ev.preventDefault(); stop(); go(at + k); } });
  var x0 = null, y0; list.addEventListener('pointerdown', function (ev) { x0 = ev.clientX; y0 = ev.clientY; });
  list.addEventListener('pointerup', function (ev) { if (x0 === null) return; var m = ev.clientX - x0, v = ev.clientY - y0; x0 = null; if (Math.abs(m) > 45 && Math.abs(m) > Math.abs(v) * 1.4) { stop(); go(at + (m < 0 ? 1 : -1)); } else if (Math.abs(m) < 6 && Math.abs(v) < 6) open(); });
  /* the whole photograph */
  var dl = el('dialog', 'cd-full', '<img alt=""><p></p>'), shut = btn('cd-x', 'Close the photograph', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg>'); dl.appendChild(shut); box.appendChild(dl); dl.setAttribute('aria-label', 'Photograph');
  var big = btn('cd-big', 'See the whole photograph', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 15v5h-5M4 4l6 6M20 20l-6-6"/></svg>'); c.appendChild(big); big.addEventListener('click', function () { open(); });
  function open() { stop(); play(); var i = S[at].querySelector('img'); dl.firstChild.src = i.src; dl.firstChild.alt = i.alt; dl.children[1].textContent = cap.textContent; dl.showModal(); }
  shut.addEventListener('click', function () { dl.close(); }); dl.addEventListener('click', function (ev) { if (ev.target === dl) dl.close(); }); dl.addEventListener('close', function () { big.focus({ preventScroll: true }); }); dl.addEventListener('keydown', function (ev) { ev.stopPropagation(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (x) { seen = x[0].isIntersecting; play(); }, { threshold: .35 }).observe(box); else seen = true;
  d.addEventListener('visibilitychange', play);
  go(0, true);
})();
