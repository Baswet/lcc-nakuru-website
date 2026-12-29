/* Church family, news gallery, sermons, past events and giving. Everything works as plain links without this file. */
(function () {
  'use strict';
  var d = document, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || d).querySelector(s); }, all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };

  /* Pictures open as you reach them */
  if (!still && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { threshold: 0, rootMargin: '0px 0px -12% 0px' });
    all('[data-in]').forEach(function (el) { el.classList.add('wait'); io.observe(el); });
  }

  /* Viewer for films and photographs. Nothing loads from YouTube until a film is chosen. */
  var moved = false, box, stage, say, count, prev, next, out, set = [], at = 0, opener = null;
  function make() {
    box = d.createElement('dialog'); box.className = 'vb'; box.setAttribute('aria-label', 'Viewer');
    box.innerHTML = '<div class="vb-top"><span class="vb-n"></span><button type="button" class="vb-x">Close</button></div><div class="vb-s"></div><div class="vb-b"><p aria-live="polite"></p><a target="_blank" rel="noopener">Open on YouTube</a><span class="vb-go"><button type="button" aria-label="Previous"><svg viewBox="0 0 44 16" aria-hidden="true"><path d="M44 8H2M9 1L2 8l7 7"/></svg></button><button type="button" aria-label="Next"><svg viewBox="0 0 44 16" aria-hidden="true"><path d="M0 8h42M35 1l7 7-7 7"/></svg></button></span></div>';
    d.body.appendChild(box);
    stage = $('.vb-s', box); say = $('.vb-b p', box); count = $('.vb-n', box); out = $('.vb-b a', box);
    var g = all('.vb-go button', box); prev = g[0]; next = g[1];
    prev.onclick = function () { show(at - 1, -1); }; next.onclick = function () { show(at + 1, 1); };
    $('.vb-x', box).onclick = function () { box.close(); };
    box.addEventListener('click', function (ev) { if (ev.target === box || ev.target === stage) box.close(); });
    box.addEventListener('close', function () { stage.textContent = ''; d.documentElement.classList.remove('vb-on'); if (opener) opener.focus({ preventScroll: true }); });
    box.addEventListener('keydown', function (ev) { if (set.length > 1 && (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft')) { ev.preventDefault(); var s = ev.key === 'ArrowRight' ? 1 : -1; show(at + s, s); } });
    var x0 = null, y0 = 0;
    stage.addEventListener('pointerdown', function (ev) { x0 = ev.clientX; y0 = ev.clientY; moved = false; });
    stage.addEventListener('pointerup', function (ev) { if (x0 === null) return; var dx = ev.clientX - x0; x0 = null; moved = Math.abs(dx) > 8; if (set.length > 1 && Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(ev.clientY - y0) * 1.4) show(at + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1); });
  }
  function show(i, way) {
    at = (i + set.length) % set.length;
    var a = set[at], id = a.getAttribute('data-film') || a.getAttribute('data-yt'), im = $('img', a), el, old = [].slice.call(stage.children);
    var t = a.getAttribute('data-title') || (a.getAttribute('aria-label') || '').replace('Play video: ', '') || (im ? im.alt : '');
    if (id && !/^[A-Za-z0-9_-]{11}$/.test(id)) return;
    if (id && way) { /* moving through the album: the still first, so swiping stays free and nothing plays unasked */
      el = d.createElement('button'); el.type = 'button'; el.className = 'vb-film'; el.setAttribute('aria-label', 'Play video: ' + t);
      el.innerHTML = '<img alt="" draggable="false"><span class="st-play"><svg class="st-tri" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></span>'; $('img', el).src = im.currentSrc || im.src;
      el.onclick = function () { if (!moved) { show(at, 0); $('.vb-x', box).focus(); } };
    } else if (id) {
      el = d.createElement('iframe'); el.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0'; el.title = t;
      el.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'; el.allowFullscreen = true; el.referrerPolicy = 'strict-origin-when-cross-origin';
    } else { el = d.createElement('img'); el.src = a.href; el.alt = im.alt; el.draggable = false; }
    el.style.setProperty('--way', way || 0);
    old.forEach(function (o) { if (o.tagName === 'IFRAME' || still) o.remove(); else { o.classList.add('bye'); setTimeout(function () { o.remove(); }, 320); } });
    stage.appendChild(el); say.textContent = t; out.hidden = !id; if (id) out.href = 'https://www.youtube.com/watch?v=' + id;
    count.textContent = set.length > 1 ? (at + 1) + ' / ' + set.length : ''; prev.parentNode.hidden = set.length < 2;
  }
  function open(a, list) { if (!box) make(); opener = a; set = list || [a]; d.documentElement.classList.add('vb-on'); box.showModal(); show(Math.max(0, set.indexOf(a)), 0); $('.vb-x', box).focus(); }
  if (typeof HTMLDialogElement === 'function') d.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('.st [data-film], .st [data-photo], .st button.play[data-yt]');
    if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button) return;
    ev.preventDefault(); ev.stopPropagation();
    var w = a.closest('[data-ng]'); open(a, w ? all('.ng-i', w).filter(function (x) { return !x.hidden; }) : null);
  }, true);

  /* Church family: one photograph opens, the others stay beside it */
  var fw = $('[data-fw]');
  if (fw) {
    var fi = all('.fw-i', fw), fa = 0, fs = null;
    var fGo = function (n, focus) {
      fa = (n + fi.length) % fi.length;
      fi.forEach(function (f, i) { f.classList.toggle('on', i === fa); $('button', f).setAttribute('aria-pressed', String(i === fa)); });
      $('[data-fw-n]', fw).textContent = fa + 1; if (focus) $('button', fi[fa]).focus();
    };
    fi.forEach(function (f, i) { $('button', f).addEventListener('click', function () { if (!fw._drag) fGo(i); }); });
    all('[data-fw-go]', fw).forEach(function (b) { b.addEventListener('click', function () { fGo(fa + +b.getAttribute('data-fw-go')); }); });
    var wall = $('.fw-wall', fw);
    wall.addEventListener('keydown', function (ev) { var s = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[ev.key]; if (s) { ev.preventDefault(); fGo(fa + s, true); } });
    wall.addEventListener('touchstart', function (ev) { fs = [ev.touches[0].clientX, ev.touches[0].clientY]; }, { passive: true });
    wall.addEventListener('touchend', function (ev) { if (!fs) return; var t = ev.changedTouches[0], dx = t.clientX - fs[0], dy = t.clientY - fs[1]; fs = null; if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) { fw._drag = true; setTimeout(function () { fw._drag = false; }, 60); fGo(fa + (dx < 0 ? 1 : -1)); } }, { passive: true });
  }

  /* Gallery: hang the chosen album in rows, every picture at its own shape */
  var ng = $('[data-ng]');
  if (ng) {
    var pics = all('.ng-i', ng), album = 'all', cols = 0;
    var hang = function () {
      var w = innerWidth; cols = w < 761 ? 1 : w < 1100 ? 2 : 3;
      var beat = cols === 1 ? [1, 2, 1, 2, 2] : cols === 2 ? [2, 3, 2, 2] : [2, 3, 2, 4, 3], frag = d.createDocumentFragment(), row, n = 0, left = 0, sum = 0;
      var on = pics.filter(function (p) { return album === 'all' || p.getAttribute('data-album') === album; });
      on.forEach(function (p, i) {
        if (!left) { left = beat[n % beat.length]; if (on.length - i === left + 1) left++; row = d.createElement('div'); row.className = 'ng-r r' + (n % 5); frag.appendChild(row); n++; sum = 0; }
        p.hidden = false; row.appendChild(p); left--; sum += parseFloat(p.style.getPropertyValue('--r')); row.style.setProperty('--sum', sum.toFixed(3)); row.style.setProperty('--gaps', row.children.length - 1);
      });
      var rest = d.createElement('div'); rest.hidden = true; pics.forEach(function (p) { if (on.indexOf(p) < 0) { p.hidden = true; rest.appendChild(p); } }); frag.appendChild(rest);
      ng.textContent = ''; ng.appendChild(frag); ng.classList.add('is-hung');
    };
    hang(); addEventListener('resize', function () { var w = innerWidth, c = w < 761 ? 1 : w < 1100 ? 2 : 3; if (c !== cols) hang(); });
    var name = $('[data-album-name]');
    all('[data-album-btn]').forEach(function (b, _, bs) {
      b.addEventListener('click', function () {
        if (b.getAttribute('aria-pressed') === 'true') return;
        bs.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        ng.classList.add('is-off'); name.classList.add('is-off');
        setTimeout(function () { album = b.getAttribute('data-album-btn'); hang(); name.textContent = album === 'all' ? 'all albums' : b.firstChild.textContent; ng.classList.remove('is-off'); name.classList.remove('is-off'); }, still ? 0 : 160);
      });
    });
  }

  /* Sermons: the picture follows the collection you point at */
  var co = $('[data-cols]');
  if (co) {
    var ca = all('a', co), ci = all('.wl-pics img', co);
    var cGo = function (n) { ca.forEach(function (a, i) { a.classList.toggle('on', i === n); }); ci.forEach(function (m, i) { m.classList.toggle('on', i === n); }); };
    ca.forEach(function (a, i) { a.addEventListener('pointerenter', function () { cGo(i); }); a.addEventListener('focus', function () { cGo(i); }); });
  }

  /* Past events: year, category, and a short first page */
  var pe = $('[data-pe]');
  if (pe) {
    var ye = all('.pe-y', pe), yb = all('.pe-years button', pe), cb = all('.pe-cats button', pe), pn = $('.pe-n', pe), pm = $('.pe-more', pe), list = $('.pe-list', pe), y = ye[0].getAttribute('data-year'), c = '', open1 = false, LIM = matchMedia('(max-width:760px)').matches ? 5 : 9;
    var ev1 = all('.pe-e', pe).map(function (el) { return { el: el, y: el.closest('.pe-y').getAttribute('data-year'), c: el.getAttribute('data-cat') }; });
    all('[hidden]', pe).forEach(function (x) { if (x !== pm) x.hidden = false; });
    var num = function (yy, cc) { return ev1.filter(function (v) { return (!yy || v.y === yy) && (!cc || v.c === cc); }).length; };
    var pGo = function () {
      var total = num(y, c), cut = !open1 && total > LIM + 3, n = 0;
      ev1.forEach(function (v) { var ok = (!y || v.y === y) && (!c || v.c === c); if (ok) n++; v.el.hidden = !ok || (cut && n > LIM); });
      all('.pe-m, .pe-cover', pe).concat(ye).forEach(function (g) { g.hidden = !$('.pe-e:not([hidden])', g); });
      yb.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-y') === y)); });
      cb.forEach(function (b) { var k = b.getAttribute('data-c'), m = num(y, k); b.setAttribute('aria-pressed', String(k === c)); $('sup', b).textContent = m; b.classList.toggle('is-0', !m); });
      pn.textContent = total ? total + (c ? ' ' + c.toLowerCase() : '') + (total === 1 ? ' event ' : ' events ') + (y ? 'in ' + y : 'from ' + ye[ye.length - 1].getAttribute('data-year') + ' to ' + ye[0].getAttribute('data-year')) : 'No ' + c.toLowerCase() + ' events are recorded for ' + y + '. Choose All years to see the others.';
      pm.hidden = !cut; $('button', pm).textContent = 'Show all ' + total + ' events';
    };
    var pSoft = function () { if (still) return pGo(); list.classList.add('is-off'); setTimeout(function () { pGo(); list.classList.remove('is-off'); }, 150); };
    pe.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b || b.classList.contains('play')) return;
      if (b.hasAttribute('data-y')) { y = b.getAttribute('data-y'); open1 = false; pSoft(); }
      else if (b.hasAttribute('data-c')) { c = b.getAttribute('data-c'); open1 = false; pSoft(); }
      else if (pm.contains(b)) { var hid = ev1.filter(function (v) { return v.el.hidden && (!y || v.y === y) && (!c || v.c === c); })[0]; open1 = true; pGo(); if (hid) $('h4 a', hid.el).focus({ preventScroll: true }); }
    });
    all('[data-ex-find]').forEach(function (a) {
      a.addEventListener('click', function (ev) {
        var k = a.getAttribute('data-ex-find').split('|'), t = d.getElementById('ev' + k[1]); if (!t) return;
        ev.preventDefault(); y = k[0]; c = ''; open1 = true; pGo(); t.scrollIntoView({ block: 'center' }); $('h4 a', t).focus({ preventScroll: true });
      });
    });
    pGo();
  }

  /* Give: the photograph opens to the full width as you scroll; choose a way to give; copy a number */
  var gr = $('[data-grow]');
  if (gr && !still) {
    gr.classList.add('is-live'); var gq = 0, gDraw = function () { gq = 0; var r = gr.getBoundingClientRect(), p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - innerHeight))); gr.style.setProperty('--p', p.toFixed(4)); $('.gw-say', gr).inert = p > .6; };
    addEventListener('scroll', function () { if (!gq) gq = requestAnimationFrame(gDraw); }, { passive: true }); addEventListener('resize', gDraw); gDraw();
  }
  var gt = all('.gw-pick [role=tab]');
  if (gt.length) {
    var gp = gt.map(function (t) { return d.getElementById(t.getAttribute('aria-controls')); });
    var gGo = function (n, focus) { gt.forEach(function (t, i) { var on = i === n; t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1; gp[i].hidden = !on; }); if (focus) gt[n].focus(); };
    gt.forEach(function (t, i) {
      t.addEventListener('click', function () { gGo(i); });
      t.addEventListener('keydown', function (ev) { var k = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: gt.length - 1 }[ev.key]; if (k === undefined) return; ev.preventDefault(); gGo((k + gt.length) % gt.length, true); });
    });
    var hash = function () { var i = gp.findIndex(function (p) { return '#' + p.id === location.hash; }); if (i >= 0) { gGo(i); $('#ways').scrollIntoView(); } return i; };
    if (hash() < 0) gGo(0); addEventListener('hashchange', hash);
  }
  all('[data-copy]').forEach(function (b) { b.hidden = false; });
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('[data-copy]'); if (!b) return;
    var v = b.getAttribute('data-copy'), was = b._was || (b._was = b.textContent), ok = function () { b.textContent = 'Copied'; b.classList.add('ok'); clearTimeout(b._t); b._t = setTimeout(function () { b.textContent = was; b.classList.remove('ok'); }, 2200); };
    var old = function () { var t = d.createElement('textarea'); t.value = v; t.style.cssText = 'position:fixed;opacity:0'; d.body.appendChild(t); t.select(); var y = false; try { y = d.execCommand('copy'); } catch (x) { } t.remove(); b.focus(); if (y) ok(); else b.textContent = v; };
    b.setAttribute('aria-live', 'polite'); if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(v).then(ok, old); else old();
  });
})();
