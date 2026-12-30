/* Daily Devotion: copy buttons, and search, categories and "View all" without leaving the page. Everything here also works as plain links. */
(function () {
  var d = document; if (!d.querySelector('.dv')) return;
  function wake(r) { [].forEach.call(r.querySelectorAll('[data-dv-copy]'), function (b) { b.hidden = false; }); }
  wake(d);
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-dv-copy]'); if (!b) return;
    var t = b.getAttribute('data-dv-copy'), was = b.getAttribute('data-was') || b.textContent.trim(); b.setAttribute('data-was', was);
    var w = b.querySelector('span') || b; function say(ok) { w.textContent = ok ? 'Copied' : 'Could not copy'; b.setAttribute('aria-live', 'polite'); clearTimeout(b.t); b.t = setTimeout(function () { w.textContent = was; }, 2200); }
    function old() { var a = d.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;top:0;opacity:0'; d.body.appendChild(a); a.select(); var ok = false; try { ok = d.execCommand('copy'); } catch (e) {} a.remove(); b.focus(); say(ok); }
    if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(t).then(function () { say(true); }, old); else old();
  });
  /* the archive swaps itself with the same part of the page the link leads to */
  var run = 0;
  function load(u, keep, back) {
    var box = d.querySelector('[data-dv-more]'), n = ++run; box.setAttribute('aria-busy', 'true');
    fetch(u.split('#')[0], { headers: { Accept: 'text/html' } }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      if (n !== run) return; var x = new DOMParser().parseFromString(h, 'text/html').querySelector('[data-dv-more]'); if (!x) throw 0;
      var typed = d.getElementById('dv-q'), val = typed.value, at = typed.selectionStart; box.replaceWith(d.adoptNode(x)); x.classList.add('is-in');
      if (keep === 'q') { var q = d.getElementById('dv-q'); q.value = val; q.focus(); try { q.setSelectionRange(at, at); } catch (e) {} }
      else if (keep) { var c = x.querySelector('.dv-cats [aria-current]'); if (c) c.focus({ preventScroll: true }); if (x.getBoundingClientRect().top < 0) x.scrollIntoView(); }
      if (!back && !d.querySelector('.dv-solo')) history.replaceState(null, '', u.indexOf('?') > -1 ? u.split('#')[0] + '#more' : 'daily-devotion.html');
    }).catch(function () { if (n === run) location.href = u; });
  }
  function form(f) { var p = []; [].forEach.call(f.elements, function (i) { if (i.name && i.value.trim()) p.push(i.name + '=' + encodeURIComponent(i.value.trim())); }); return 'daily-devotion.html' + (p.length ? '?' + p.join('&') : ''); }
  var wait; d.addEventListener('input', function (ev) { if (ev.target.id !== 'dv-q') return; clearTimeout(wait); wait = setTimeout(function () { load(form(ev.target.form), 'q'); }, 350); });
  d.addEventListener('submit', function (ev) { if (!ev.target.closest('[data-dv-more]')) return; ev.preventDefault(); clearTimeout(wait); load(form(ev.target), 'q'); });
  d.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-dv-more] :is(.dv-cats,.dv-all,.dv-pg) a'); if (!a || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.button) return; ev.preventDefault(); load(a.getAttribute('href'), 'c');
  });
  /* the reading line: how far through the message, and which part is on screen */
  var rail = d.querySelector('.dv-rail'), read = d.querySelector('.dv-read'); if (rail && read) {
    var bar = rail.querySelector('i'), ls = [].slice.call(rail.querySelectorAll('a')), tick = 0;
    var step = function () { tick = 0; var r = read.getBoundingClientRect(), p = Math.max(0, Math.min(1, (innerHeight * .55 - r.top) / r.height)); bar.style.setProperty('--p', p.toFixed(3)); var at = 0; ls.forEach(function (a, i) { var x = d.querySelector(a.getAttribute('href')); if (x && x.getBoundingClientRect().top < innerHeight * .5) at = i; }); ls.forEach(function (a, i) { if (i === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); };
    addEventListener('scroll', function () { if (!tick) tick = requestAnimationFrame(step); }, { passive: true }); step();
  }
})();
