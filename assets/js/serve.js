/* Departments, Outreach, We-Care: reveal once, the form dialog, and sending.
   A thank-you is shown only when the server answers that the record was saved. */
(function () {
  var d = document, root = d.documentElement, all = function (s, c) { return [].slice.call((c || d).querySelectorAll(s)); };
  var secs = all('.sv [data-in]');
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion:reduce)').matches) secs.forEach(function (s) { s.classList.add('in'); });
  else {
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -22% 0px' });
    secs.forEach(function (s) { io.observe(s); });
  }

  /* Momentum: a line of words chooses which table is lit, or which photograph is shown */
  all('[data-pick]').forEach(function (s) {
    var b = all('ul button', s);
    b.forEach(function (x, i) {
      var on = function () { s.setAttribute('data-on', i); b.forEach(function (y, j) { y.setAttribute('aria-pressed', String(i === j)); }); };
      x.addEventListener('click', on); x.addEventListener('focus', on);
      x.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') on(); });
    });
  });

  /* prayer: an announced night leaves the list once it has ended, and joins the nights already held */
  function sweep() {
    var now = Date.now();
    all('[data-until]').forEach(function (x) { if (Date.parse(x.getAttribute('data-until')) <= now) x.hidden = true; });
    all('[data-after]').forEach(function (x) { if (Date.parse(x.getAttribute('data-after')) <= now) x.hidden = false; });
    all('[data-pray-next]').forEach(function (u) { var n = u.parentNode.querySelector('[data-pray-none]'); if (n) n.hidden = [].some.call(u.children, function (x) { return !x.hidden; }); });
  }
  var nx = all('[data-pray-next]');
  if (nx.length) {
    sweep();
    var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
    var clock = function (t) { var p = t.split(':'), h = +p[0]; return [(h % 12 || 12) + ':' + p[1], h < 12 ? 'am' : 'pm']; };
    var span = function (s) { var a = clock(s[0]), b = s[1] && clock(s[1]); return !b ? 'from ' + a.join('\u00a0') : (a[1] !== b[1] ? a.join('\u00a0') : a[0]) + ' to ' + b.join('\u00a0'); };
    var MON = 'January February March April May June July August September October November December'.split(' '), DAY = 'Sunday Monday Tuesday Wednesday Thursday Friday Saturday'.split(' ');
    var okD = /^\d{4}-\d\d-\d\d$/, okT = /^([01]\d|2[0-3]):[0-5]\d$/;
    var ends = function (ev) {
      if (!okD.test(ev.date)) return okD.test(ev.until) ? Date.parse(ev.until + 'T23:59:00+03:00') : Infinity;
      var st = okT.test(ev.start) ? ev.start : '', en = okT.test(ev.end) ? ev.end : st >= '18:00' ? '06:00' : '23:59', u = okD.test(ev.until), t = Date.parse((u ? ev.until : ev.date) + 'T' + en + ':00+03:00');
      return st && en <= st && !u ? t + 864e5 : t;
    };
    var pic = function (u) { return /^assets\/(img|uploads|photos)\/[\w./-]+$/.test(u || '') && u.indexOf('..') < 0 ? u : ''; };
    var ics = function (ev) {
      var a = new Date(ev.date + 'T' + ev.start + ':00+03:00').toISOString().replace(/[-:]|\.\d+/g, ''), k = function (x) { return String(x || '').replace(/[\\,;]/g, '\\$&').replace(/\s+/g, ' '); };
      return 'data:text/calendar;charset=utf-8,' + encodeURIComponent(['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//LCC Nakuru//Prayer//EN', 'BEGIN:VEVENT', 'UID:' + k(ev.id) + '@lcc-nakuru', 'DTSTAMP:' + a, 'DTSTART:' + a, 'SUMMARY:' + k(ev.title) + ' at LCC Nakuru', 'LOCATION:' + k(ev.venue), 'END:VEVENT', 'END:VCALENDAR', ''].join('\r\n')).replace(/'/g, '%27');
    };
    /* keep in step with card() in tools/prayer_page.py */
    var pyCard = function (ev) {
      var u = isFinite(ends(ev)) ? ' data-until="' + new Date(ends(ev)).toISOString() + '"' : '';
      if (!okD.test(ev.date)) return '<li class="py-soon"' + u + '><h3>' + esc(ev.title) + '</h3><p>' + esc(ev.text) + '</p></li>';
      var q = ev.date.split('-').map(Number), dt = new Date(Date.UTC(q[0], q[1] - 1, q[2])), t = okT.test(ev.start) ? clock(ev.start).join(' ') : '', po = pic(ev.poster), day = DAY[dt.getUTCDay()];
      if (t && okT.test(ev.end)) t += ' to ' + clock(ev.end).join(' ');
      return '<li class="py-night' + (po ? '' : ' no-po') + '"' + u + '>' + (po ? '<figure><img src="' + esc(po) + '" alt="Church poster for ' + esc(ev.title) + ', ' + day + ' ' + q[2] + ' ' + MON[q[1] - 1] + ' ' + q[0] + '"></figure>' : '') +
        '<div class="py-date"><p class="py-num"><time datetime="' + ev.date + '"><b>' + q[2] + '</b><span>' + MON[q[1] - 1] + '</span></time></p><p class="py-at">' + day + (t ? ', ' + t : '') + '</p></div><div class="py-what"><h3>' + esc(ev.title) + '</h3>' +
        (ev.with ? '<p class="py-with">With ' + esc(ev.with) + '</p>' : '') + '<p>' + esc(ev.text) + '</p><p class="py-place">' + esc(ev.venue) + '</p>' +
        '<p class="sv-act"><a class="btn btn-clay" rel="noopener" target="_blank" href="https://www.google.com/maps/search/?api=1&amp;query=Deliverance+Church+Nakuru+Kariba+Street">Get directions</a>' + (t ? '<a class="sv-go" download="' + esc(ev.id) + '.ics" href="' + ics(ev) + '">Add to my calendar</a>' : '') + '</p></div></li>';
    };
    /* what the office has changed in the admin since the page was built */
    if (location.protocol !== 'file:') fetch('data/content.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
      var p = c && c.prayer; if (!p || !p.events || !p.programmes) return;
      var up = p.events.filter(function (x) { return x.published && !x.done && ends(x) > Date.now(); }).sort(function (a, b) { return (a.date ? a.date + (a.start || '') : '9') < (b.date ? b.date + (b.start || '') : '9') ? -1 : 1; });
      var key = function (x) { return [x.title, x.date, x.start, x.end, x.until, x.venue, x.with, x.text, x.poster].join('|'); };
      nx.forEach(function (u) { if (u.getAttribute('data-key') !== up.map(key).join('~')) u.innerHTML = up.map(pyCard).join(''); });
      all('[data-pray-also]').forEach(function (u) {
        u.innerHTML = p.programmes.filter(function (g) { return g.published && !d.querySelector('[data-pt="' + g.id + '"]') && g.sessions && g.sessions[0]; }).map(function (g) {
          var n = '<b>' + esc(g.name) + '</b>';
          return '<li data-prog="' + esc(g.id) + '">' + (/^[\w-]+\.html(#[\w-]+)?$/.test(g.link || '') ? '<a href="' + g.link + '">' + n + '</a>' : n) + '<span>' + esc(g.line) + '</span><small>' + esc((g.day ? g.day + ', ' : '') + g.sessions.map(span).join(' and ')) + '</small></li>';
        }).join('');
      });
      p.programmes.forEach(function (g) {
        all('[data-pd="' + g.id + '"]').forEach(function (x) { x.textContent = g.day ? 'Every ' + g.day : g.kind === 'monthly' ? 'Every month' : 'Announced nights'; });
        all('[data-prog="' + g.id + '"]').forEach(function (x) { x.hidden = !g.published; });
        if (!g.sessions || !g.sessions[0] || !okT.test(g.sessions[0][0])) return;
        var c0 = clock(g.sessions[0][0]);
        all('[data-pt="' + g.id + '"]').forEach(function (x) { x.innerHTML = c0[0] + '<small>' + c0[1] + '</small>'; });
        all('[data-ps="' + g.id + '"]').forEach(function (x) { var t = g.sessions.length > 1 ? g.sessions.map(span).join(' and ') : g.sessions[0][1] ? 'until ' + clock(g.sessions[0][1]).join(' ') : ''; x.textContent = t.charAt(0).toUpperCase() + t.slice(1); });
      });
      all('[data-pray-done]').forEach(function (u) {
        p.events.filter(function (x) { return x.published && okD.test(x.date) && x.programme === u.getAttribute('data-pray-done') && (x.done || ends(x) <= Date.now()); }).forEach(function (x) {
          var li = all('[data-id]', u).filter(function (l) { return l.getAttribute('data-id') === x.id; })[0], q = x.date.split('-').map(Number);
          if (li) { li.hidden = false; return; }
          li = d.createElement('li'); li.setAttribute('data-id', x.id);
          li.innerHTML = '<time datetime="' + x.date + '">' + q[2] + ' ' + MON[q[1] - 1] + ' ' + q[0] + '</time><b>' + esc(x.title) + '</b>' + (/^[\w-]{11}$/.test(x.video || '') ? '<a href="https://www.youtube.com/watch?v=' + x.video + '" rel="noopener" target="_blank">Watch</a>' : '');
          u.insertBefore(li, u.firstChild);
        });
      });
      sweep();
    }).catch(function () {});
  }

  /* dialog */
  var opener = null;
  function face(dlg, slug) {
    all('[data-face]', dlg).forEach(function (i) { i.hidden = i.getAttribute('data-face') !== (slug || 'ushering'); });
    all('[data-line]', dlg).forEach(function (p) { p.hidden = p.getAttribute('data-line') !== slug; });
    var t = dlg.querySelector('[data-team]'), s = dlg.querySelector('select[name=department],select[name=area]');
    if (t && s) t.textContent = slug && s.value ? s.options[s.selectedIndex].text : 'a department';
  }
  function open(dlg, slug, from) {
    opener = from;
    var form = dlg.querySelector('form'), done = dlg.querySelector('.sv-done'), sel = dlg.querySelector('select[name=department],select[name=area]');
    if (done && !done.hidden) { done.hidden = true; form.hidden = false; }
    if (sel) { sel.value = slug || ''; if (slug) err(sel, ''); }
    face(dlg, slug); root.classList.add('sv-lock'); dlg.showModal(); form.scrollTop = 0; dlg.querySelector('h2').focus({ preventScroll: true });
  }
  all('.sv-dlg').forEach(function (dlg) {
    if (!dlg.showModal) return;
    var down = false;
    dlg.addEventListener('mousedown', function (e) { down = e.target === dlg; });
    dlg.addEventListener('click', function (e) { if ((e.target === dlg && down) || e.target.closest('[data-close]')) dlg.close(); });
    dlg.addEventListener('close', function () { root.classList.remove('sv-lock'); if (opener) opener.focus({ preventScroll: true }); opener = null; });
    dlg.addEventListener('change', function (e) { if (e.target.name === 'department') face(dlg, e.target.value); });
  });
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-join],[data-area]'); if (!a) return;
    var dlg = d.getElementById(a.hasAttribute('data-join') ? 'join' : 'offer'); if (!dlg || !dlg.showModal) return;
    e.preventDefault(); open(dlg, a.getAttribute('data-join') || a.getAttribute('data-area') || '', a);
  });

  /* home churches: the red house takes the name of the visitor's own neighbourhood */
  var area = d.getElementById('h-area'), you = d.getElementById('hc-you');
  if (area && you) area.addEventListener('input', function () { var v = area.value.trim(); you.textContent = v ? (v.length > 16 ? v.slice(0, 15) + '…' : v) : 'Your home'; you.ownerSVGElement.classList.toggle('on', !!v); });
  all('[data-wish]').forEach(function (a) { a.addEventListener('click', function () { var s = d.getElementById('h-wish'); if (s) { s.value = a.getAttribute('data-wish'); err(s, ''); } }); });

  /* checking */
  function err(el, msg) {
    var p = d.getElementById(el.id + '-e'); if (p) p.textContent = msg;
    if (msg) el.setAttribute('aria-invalid', 'true'); else el.removeAttribute('aria-invalid');
  }
  function check(el) {
    var box = el.type === 'checkbox', v = box && !el.checked ? '' : el.value.trim(), lab = el.id && d.querySelector('label[for="' + el.id + '"]'), n = lab ? lab.firstChild.textContent.trim().toLowerCase() : 'this', m = '';
    if (el.required && !v) m = box ? 'Please tick this box so that we may contact you.' : el.tagName === 'SELECT' ? 'Please choose one.' : 'Please add ' + (/^(full name|phone number|email)/.test(n) ? 'your ' + n : 'an answer') + '.';
    else if (v && el.type === 'tel' && !/^\+?\d{9,15}$/.test(v.replace(/[\s().-]/g, ''))) m = 'Please check the number, for example 0712 345 678.';
    else if (v && el.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) m = 'Please check the email address.';
    err(el, m); return !m;
  }

  /* sending */
  all('form[data-serve]').forEach(function (form) {
    var st = form.querySelector('.sv-status'), btn = form.querySelector('[type=submit]'), lab = btn.querySelector('span'), word = lab.textContent, busy = false;
    var fields = all('input,select,textarea', form).filter(function (x) { return x.id; });
    var say = function (t, info) { st.className = 'sv-status' + (t ? ' on' : '') + (info ? ' info' : ''); st.innerHTML = t; if (t) st.scrollIntoView({ block: 'nearest' }); };
    var telA = d.querySelector('.site-footer a[href^="tel:"]'), call = ' Please call ' + (telA ? '<a href="' + telA.getAttribute('href') + '">' + telA.textContent + '</a>' : 'the church office') + '.';
    fields.forEach(function (el) { el.addEventListener('blur', function () { if ((el.type !== 'checkbox' && el.value.trim()) || el.hasAttribute('aria-invalid')) check(el); }); el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) check(el); }); });
    form.addEventListener('submit', function (ev) {
      ev.preventDefault(); if (busy) return;
      var bad = fields.filter(function (el) { return !check(el); });
      if (bad.length) { say(bad.length === 1 ? 'One answer needs your attention.' : bad.length + ' answers need your attention.'); bad[0].focus(); return; }
      if (/github\.io$/.test(location.hostname) || location.protocol === 'file:') { say('Online forms are not active on this preview, so <b>nothing was sent</b>.' + call, 1); return; }
      busy = true; btn.setAttribute('aria-busy', 'true'); lab.textContent = 'Sending'; say('');
      var ctl = 'AbortController' in window ? new AbortController() : null, tm = setTimeout(function () { if (ctl) ctl.abort(); }, 25000), sig = ctl ? { signal: ctl.signal } : {};
      fetch('api/csrf.php', Object.assign({ credentials: 'same-origin', cache: 'no-store' }, sig)).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (t) {
        var fd = new FormData(form); fd.append('csrf', t.token);
        return fetch('api/submit.php', Object.assign({ method: 'POST', body: fd, credentials: 'same-origin' }, sig));
      }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); }).then(function (x) {
        if (!x.ok || x.j.ok !== true || !x.j.saved) {
          if (x.j.fields) Object.keys(x.j.fields).forEach(function (k) { var el = form.elements[k]; if (el && el.id) err(el, x.j.fields[k]); });
          var first = form.querySelector('[aria-invalid=true]'); say(x.j.error ? esc(x.j.error) : 'We could not send this just now.' + call); if (first) first.focus(); return;
        }
        var box = form.parentNode.querySelector('.sv-done'), who = (form.elements.name.value.trim().split(/\s+/)[0] || '');
        box.querySelector('[data-who]').textContent = who ? ', ' + who : ''; box.querySelector('[data-msg]').textContent = x.j.message;
        form.reset(); form.hidden = true; box.hidden = false; box.querySelector('h2').focus();
      }).catch(function () { say('We could not send this, so nothing was saved. Your answers are still here: check your connection and try again.' + call); })
        .then(function () { clearTimeout(tm); busy = false; btn.removeAttribute('aria-busy'); lab.textContent = word; });
    });
  });
  function esc(s) { var x = d.createElement('i'); x.textContent = s; return x.innerHTML; }
  // the week: mark today, by the clock in Nakuru
  var wk = d.querySelector('[data-week]');
  if (wk) { var t = wk.querySelector('[data-day="' + new Date().toLocaleDateString('en-GB', { weekday: 'long', timeZone: 'Africa/Nairobi' }) + '"]'); if (t) t.classList.add('now'); }
  // copy a payment number; the number itself always stays on the page to read
  [].forEach.call(d.querySelectorAll('[data-cp]'), function (b) {
    var w = b.firstElementChild, say = d.querySelector('[data-cp-say]'), v = b.getAttribute('data-cp'), t;
    b.hidden = false;
    var done = function (ok) {
      w.textContent = ok ? 'Copied' : 'Press and hold'; b.classList.toggle('is-done', ok);
      if (say) say.textContent = ok ? v + ' copied' : 'Copying did not work. Please write the number down.';
      clearTimeout(t); t = setTimeout(function () { w.textContent = 'Copy'; b.classList.remove('is-done'); if (say) say.textContent = ''; }, 2600);
    };
    var old = function () {
      var x = d.createElement('textarea'), ok = false; x.value = v; x.setAttribute('readonly', ''); x.style.cssText = 'position:fixed;top:0;opacity:0;font-size:16px'; d.body.appendChild(x); x.select();
      try { ok = d.execCommand('copy'); } catch (e) {} x.remove(); b.focus({ preventScroll: true }); done(ok);
    };
    b.addEventListener('click', function () { if (navigator.clipboard && isSecureContext) navigator.clipboard.writeText(v).then(function () { done(true); }, old); else old(); });
  });
})();
