/* LCC Nakuru — progressive enhancement. The site works without JS. */
(function () {
  'use strict';
  var d = document;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); };

  /* Lite YouTube: load the privacy-enhanced iframe only on click */
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest('button.play[data-yt]');
    if (!b) return;
    var id = b.getAttribute('data-yt');
    if (!/^[A-Za-z0-9_-]{11}$/.test(id)) return;
    var f = d.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0' + (+b.getAttribute('data-start') > 0 ? '&start=' + (+b.getAttribute('data-start')) : '');
    f.title = b.getAttribute('aria-label').replace('Play video: ', '');
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    f.allowFullscreen = true;
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    [].forEach.call(d.querySelectorAll('iframe'), function (x) { if (x.__play) x.replaceWith(x.__play); }); // one film at a time
    f.__play = b;
    b.parentNode.appendChild(f);
    b.remove();
    f.focus();
  });

  /* Youth Ablaze film: start at a chapter, or move there while it plays */
  d.addEventListener('click', function (ev) {
    var c = ev.target.closest('[data-cue]');
    if (!c) return;
    var s = c.closest('section'), t = +c.getAttribute('data-cue'), p = s.querySelector('button.play[data-yt]'), f = s.querySelector('iframe');
    if (p) { p.setAttribute('data-start', t); p.click(); } else if (f) { f.src = f.src.replace(/&start=\d+|$/, '&start=' + t); }
    [].forEach.call(s.querySelectorAll('[data-cue]'), function (x) { if (x === c) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
    s.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  });

  /* A short silent film: fetched and played only while it is on screen, and it can be stopped */
  [].forEach.call(d.querySelectorAll('video[data-silent]'), function (v) {
    var b = v.parentNode.querySelector('button'), held = matchMedia('(prefers-reduced-motion:reduce)').matches, seen = false;
    var set = function () {
      if (seen && !held) { if (!v.src) v.src = v.getAttribute('data-silent'); var r = v.play(); if (r && r.catch) r.catch(function () {}); } else v.pause();
      if (b) { b.textContent = held ? 'Play' : 'Pause'; b.setAttribute('aria-label', (held ? 'Play' : 'Pause') + ' the silent film'); }
    };
    if (b) { b.removeAttribute('aria-pressed'); b.addEventListener('click', function () { held = !held; seen = true; set(); }); }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; set(); }, { rootMargin: '80px' }).observe(v);
    set();
  });

  /* Sermon library filter + search */
  var lib = d.getElementById('library');
  function bindFilters() {
    if (!lib) return;
    var chips = d.querySelectorAll('.chip[data-filter]'), q = d.getElementById('q'), cat = 'all';
    var more = d.getElementById('more'), LIMIT = 12, expanded = !more;
    var apply = function () {
      var term = (q && q.value || '').trim().toLowerCase(), n = 0;
      var cap = !expanded && cat === 'all' && !term;
      [].forEach.call(lib.querySelectorAll('.video'), function (v) {
        var ok = (cat === 'all' || v.getAttribute('data-cat') === cat) && (!term || v.getAttribute('data-title').indexOf(term) > -1);
        if (ok) n++;
        v.hidden = !ok || (cap && n > LIMIT);
      });
      if (more) { more.hidden = !(cap && n > LIMIT); more.textContent = 'Show all ' + n + ' videos'; }
      var em = d.getElementById('empty'); if (em) em.hidden = n > 0;
      var c = d.getElementById('count'); if (c) c.textContent = cap && n > LIMIT ? 'Showing ' + LIMIT + ' of ' + n + ' videos' : n + (n === 1 ? ' video' : ' videos');
    };
    [].forEach.call(chips, function (c) {
      c.addEventListener('click', function () {
        cat = c.getAttribute('data-filter');
        [].forEach.call(chips, function (x) { x.setAttribute('aria-pressed', String(x === c)); });
        apply();
      });
    });
    if (q) q.addEventListener('input', apply);
    if (more) more.addEventListener('click', function () { expanded = true; apply(); var v = lib.querySelectorAll('.video')[LIMIT]; if (v) { var b = v.querySelector('button'); if (b) b.focus(); } });
    apply();
  }
  bindFilters();

  /* Sermon collections (REF-021): a tile picks the matching library filter */
  d.addEventListener('click', function (ev) {
    var t = ev.target.closest && ev.target.closest('[data-pick]');
    if (!t) return;
    var chip = d.querySelector('.chip[data-filter="' + t.getAttribute('data-pick') + '"]');
    if (chip) chip.click();
  });

  /* Reveal on scroll */
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    [].forEach.call(d.querySelectorAll('.sec .card, .intent, .video, .event'), function (el) { el.classList.add('reveal'); io.observe(el); });
    /* REF-049: staggered reveal for list-like groups across the site */
    ['.mn-list li', '.mn-tiles > *', '.sm-bento > *', '.sm-rows li', '.ev-row', '.cf-sp li', '.cf-week-box li', '.cf-cards article', '.gv-grid > *', '.gv-areas li', '.nw-latest li', '.nw-card', '.gl-item', '.ct-rows li', '.ct-faq details', '.pillars > *', '.blocks > *', '.ab-line li', '.ab-photos img', '.ld-voices li'].forEach(function (sel) {
      [].forEach.call(d.querySelectorAll(sel), function (el, i) {
        if (el.classList.contains('reveal')) return;
        el.classList.add('reveal-up'); el.style.setProperty('--rd', (Math.min(i, 6) * 0.07) + 's'); io.observe(el);
      });
    });
  }

  /* Forms: POST to api/submit.php when the site runs on PHP hosting.
     On static hosting (GitHub Pages) nothing is sent anywhere; we show the phone/email instead. */
  [].forEach.call(d.querySelectorAll('form[data-form]'), function (form) {
    var status = form.querySelector('.form-status');
    var show = function (cls, msg) { status.className = 'form-status show ' + cls; status.innerHTML = msg; };
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var bad = [];
      [].forEach.call(form.querySelectorAll('[required]'), function (el) {
        var ok = el.type === 'checkbox' ? el.checked : el.value.trim() !== '';
        el.setAttribute('aria-invalid', String(!ok)); if (!ok) bad.push(el);
      });
      if (bad.length) { show('err', 'Please complete the highlighted fields.'); bad[0].focus(); return; }
      var fallback = 'Online forms are not active on this preview site yet, so <b>nothing was sent</b>. Please call <a href="tel:+254722864864">0722 864 864</a> or email <a href="mailto:lccnakuru@yahoo.com">lccnakuru@yahoo.com</a>.';
      var failed = 'Sorry, we could not send this just now. Please call <a href="tel:+254722864864">0722 864 864</a> or email <a href="mailto:lccnakuru@yahoo.com">lccnakuru@yahoo.com</a>.';
      if (/github\.io$/.test(location.hostname) || location.protocol === 'file:') { show('info', fallback); return; }
      var submit = form.querySelector('[type=submit]'); submit.disabled = true;
      fetch('api/csrf.php', { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (t) {
          var fd = new FormData(form); fd.append('csrf', t.token);
          return fetch(form.getAttribute('action'), { method: 'POST', body: fd, credentials: 'same-origin' });
        })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw j; return j; }); })
        .then(function () { form.reset(); show('ok', form.dataset.form === 'prayer' ? 'Thank you. Your prayer request was sent privately to the pastoral team.' : 'Thank you. Your message was sent to the church office.'); })
        .catch(function (j) { show(j && j.error ? 'err' : 'info', j && j.error ? esc(j.error) : failed); })
        .then(function () { submit.disabled = false; });
    });
  });

  /* Haven pages (Plan your visit, Testimonies): step picker tabs, one-at-a-time carousels, gentle reveals. */
  [].forEach.call(d.querySelectorAll('[data-picker]'), function (pk) {
    var tabs = [].slice.call(pk.querySelectorAll('[role=tab]')), panels = [].slice.call(pk.querySelectorAll('[role=tabpanel]'));
    var sel = function (i, focus) {
      i = (i + tabs.length) % tabs.length;
      tabs.forEach(function (t, j) { t.setAttribute('aria-selected', String(j === i)); t.tabIndex = j === i ? 0 : -1; });
      panels.forEach(function (p, j) { if (j === i) p.removeAttribute('data-hidden'); else p.setAttribute('data-hidden', ''); });
      if (focus) tabs[i].focus();
    };
    var cur = function () { return tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; }); };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { sel(i); });
      t.addEventListener('keydown', function (ev) {
        var k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[ev.key];
        if (k) { ev.preventDefault(); sel(i + k, true); }
        if (ev.key === 'Home') { ev.preventDefault(); sel(0, true); }
        if (ev.key === 'End') { ev.preventDefault(); sel(tabs.length - 1, true); }
      });
    });
    var nx = pk.querySelector('[data-next]'); if (nx) nx.addEventListener('click', function () { sel(cur() + 1); });
  });

  /* Generic carousel: [data-slide] items, [data-carousel-nav] with [data-prev]/[data-next], optional [data-count], [data-dots] i, [data-thumb], [data-live].
     Items are re-read on every move, so content hydrated later (approved testimonies) works without re-binding. */
  var initCarousel = function (box) {
    var nav = box.querySelector('[data-carousel-nav]'), i = 0;
    var q = function (sel) { return [].slice.call(box.querySelectorAll(sel)); };
    if (!nav || box.goTo) return;
    var show = function (n, announce) {
      var items = q('[data-slide]'), thumbs = q('[data-thumb]'), dots = q('[data-dots] i'), count = box.querySelector('[data-count]'), live = box.querySelector('[data-live]');
      if (!items.length) return;
      var on = items.length > 1;
      box.classList.toggle('is-carousel', on); nav.hidden = !on;
      i = ((n % items.length) + items.length) % items.length;
      items.forEach(function (it, j) {
        var rel = j - i; if (rel > items.length / 2) rel -= items.length; if (rel < -items.length / 2) rel += items.length;
        it.classList.toggle('on', j === i); it.setAttribute('aria-hidden', String(on && j !== i)); it.setAttribute('data-rel', String(rel));
      });
      thumbs.forEach(function (th, j) { th.classList.toggle('on', j === i); th.setAttribute('aria-pressed', String(j === i)); });
      dots.forEach(function (dt, j) { dt.classList.toggle('on', j === i); });
      if (count) count.textContent = (i + 1 < 10 ? '0' : '') + (i + 1) + ' • ' + (items.length < 10 ? '0' : '') + items.length;
      box.dispatchEvent(new CustomEvent('slide', { detail: i }));
      if (live && announce) live.textContent = 'Item ' + (i + 1) + ' of ' + items.length;
    };
    nav.querySelector('[data-prev]').addEventListener('click', function () { show(i - 1, true); });
    nav.querySelector('[data-next]').addEventListener('click', function () { show(i + 1, true); });
    box.addEventListener('click', function (ev) {
      var th = ev.target.closest('[data-thumb]'), it = ev.target.closest('[data-slide]');
      if (th) show(q('[data-thumb]').indexOf(th), true);
      else if (it && !ev.target.closest('a,button,summary') && it.getAttribute('data-rel') !== '0') show(q('[data-slide]').indexOf(it), true);
    });
    box.addEventListener('keydown', function (ev) { if (ev.target.closest('input,textarea,select')) return; if (ev.key === 'ArrowRight') show(i + 1, true); if (ev.key === 'ArrowLeft') show(i - 1, true); });
    box.goTo = show;
    show(0);
  };
  [].forEach.call(d.querySelectorAll('[data-carousel]'), initCarousel);

  /* Conference countdown (REF-009): counts down to the verified start date; hides itself once the date has passed. */
  var cd = d.querySelector('[data-countdown]');
  if (cd) {
    var target = Date.parse(cd.getAttribute('data-countdown'));
    var cell = function (k) { return cd.querySelector('[data-cd=' + k + ']'); };
    var tick = function () {
      var t = Math.floor((target - Date.now()) / 1000);
      if (!(t > 0)) { cd.hidden = true; return false; }
      var pad = function (n) { return (n < 10 ? '0' : '') + n; };
      cell('d').textContent = Math.floor(t / 86400); cell('h').textContent = pad(Math.floor(t % 86400 / 3600));
      cell('m').textContent = pad(Math.floor(t % 3600 / 60)); cell('s').textContent = pad(t % 60);
      return true;
    };
    if (tick()) setInterval(tick, 1000);
  }

  if ('IntersectionObserver' in window) {
    var hio = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); hio.unobserve(x.target); } }); }, { rootMargin: '0px 0px -10% 0px' });
    [].forEach.call(d.querySelectorAll('.haven .hv-h2, .haven .hv-lede, .hv-verse blockquote, .haven .hv-box, .haven .hv-arch, .haven .hv-frame, .haven .tm-process li'), function (el) { el.setAttribute('data-reveal', ''); hio.observe(el); });
  }

  /* Testimonies. Records are shown only with approved === true and consent === true.
     They come from the page itself, then from data/content.json. Without any, the built page (Scripture, themes, invitation) stays as it is. */
  var TQ = { salvation: 'Salvation', healing: 'Healing', provision: 'Provision', family: 'Family', deliverance: 'Deliverance', prayer: 'Answered prayer', other: 'Thanksgiving' };
  var tq = [], tqGrid = d.querySelector('[data-tq-grid]'), tqRead = d.querySelector('[data-tq-read]'), tqIdx = d.querySelector('.tq-index'), tqBar = d.querySelector('[data-tq-filter]'), tqF = 'all';
  var tqCat = function (t) { return TQ[t.category] ? t.category : 'other'; };
  var tqWho = function (t) { return t.anonymous || !t.name ? 'Anonymous' : t.name; };
  var tqVid = function (t) { return /^[\w-]{11}$/.test(t.video || '') ? t.video : ''; };
  var tqPic = function (t) { return !t.anonymous && /^assets\/(uploads|photos)\/[\w.-]+$/.test(t.photo || '') ? t.photo : ''; };
  var tqCut = function (t, n) { var x = String(t.excerpt || t.story || '').replace(/\s+/g, ' ').trim(); return x.length <= n ? x : x.slice(0, n).replace(/\s+\S*$/, '').replace(/[.,;:!?]+$/, '') + '…'; };
  var tqFilter = function (f) {
    var n = 0; tqF = f;
    [].forEach.call(tqBar.children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-f') === f)); });
    [].forEach.call(tqGrid.querySelectorAll('[data-c]'), function (x) {
      var ok = f === 'all' || x.getAttribute('data-c') === f || (f === 'video' && x.hasAttribute('data-v')) || (f === 'written' && x.hasAttribute('data-s') && !x.hasAttribute('data-v'));
      x.hidden = !ok; if (ok && x.hasAttribute('data-s')) n++;
    });
    d.querySelector('[data-tq-status]').textContent = tq.length ? n + (n === 1 ? ' story' : ' stories') + (n ? '' : '. None in this theme yet.') : f === 'all' ? '' : 'No story about ' + TQ[f].toLowerCase() + ' has been published yet.';
  };
  var tqRoute = function (ev) {
    if (!tqRead) return;
    var m = /^#story-([\w-]+)$/.exec(location.hash), i = m ? tq.findIndex(function (t) { return String(t.id) === m[1]; }) : -1;
    var was = !tqRead.hidden;
    tqRead.hidden = i < 0; tqIdx.hidden = i >= 0;
    if (i < 0) { tqRead.innerHTML = ''; if (m && ev) location.hash = 'stories'; if (was && location.hash === '#stories') tqIdx.scrollIntoView(); return; }
    var t = tq[i], v = tqVid(t), p = tqPic(t), pv = tq[(i - 1 + tq.length) % tq.length], nx = tq[(i + 1) % tq.length], u = location.href, yr = (/\b(19|20)\d\d\b/.exec(t.date || '') || [''])[0];
    var paras = String(t.story || '').split('\n').filter(function (x) { return x.trim(); }).map(function (x) { return '<p>' + esc(x) + '</p>'; }).join('') + (Array.isArray(t.sections) ? t.sections : []).map(function (s) { return '<h3>' + esc(s.h) + '</h3><p>' + esc(s.text) + '</p>'; }).join('');
    var own = t.quote ? '<blockquote class="tq-own"><p>“' + esc(t.quote) + '”</p><cite>' + esc(tqWho(t)) + ', in their own words</cite></blockquote>' : '', st = Math.max(0, parseInt(t.start, 10) || 0);
    var vs = t.verse && t.verse.text ? '<aside class="tq-verse"><p>' + esc(t.verse.text) + '</p><b>' + esc(t.verse.ref) + '</b>' + (t.verse.note ? '<small>' + esc(t.verse.note) + '</small>' : '') + '</aside>' : '';
    tqRead.innerHTML = '<a class="tq-back" href="#stories">← All stories</a><header><p class="tq-in">' + esc(TQ[tqCat(t)]) + '</p><h2 id="tq-r-h">' + esc(t.title) + '</h2><div class="tq-by">' + (p ? '<img src="' + esc(p) + '" alt="' + esc(tqWho(t)) + '">' : '<span aria-hidden="true">“</span>') + '<p><b>' + esc(tqWho(t)) + '</b>' + (t.date ? '<br>' + esc(t.date) : '') + '<br>' + (t.draft ? 'Draft, not yet approved' : 'Published with permission') + '</p></div></header>' +
      (v ? '<figure class="video tq-film"><div class="frame"><img src="https://i.ytimg.com/vi/' + v + '/hqdefault.jpg" alt="" width="480" height="360"><button class="play" type="button" data-yt="' + v + '" data-start="' + st + '" aria-label="Play video: ' + esc(t.title) + '"></button></div>' + (t.source ? '<figcaption>From LCC’s own recording: ' + esc(t.source) + '</figcaption>' : '') + '</figure>' : '') + own +
      '<div class="tq-body' + (v ? '' : ' wide') + '">' + (yr ? '<p class="tq-year" aria-hidden="true">' + yr + '</p>' : '') + '<div class="tq-text">' + paras + vs + '</div></div>' +
      '<div class="tq-pass"><b>Pass it on</b><button type="button" data-tq-link>Copy link</button><a href="https://wa.me/?text=' + encodeURIComponent(t.title + ' ' + u) + '" target="_blank" rel="noopener">WhatsApp</a><a href="https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(u) + '" target="_blank" rel="noopener">Facebook</a><span role="status" aria-live="polite"></span></div>' +
      (tq.length > 1 ? '<nav class="tq-step" aria-label="More stories"><a href="#story-' + esc(pv.id) + '"><small>← Previous</small>' + esc(pv.title) + '</a><a href="#story-' + esc(nx.id) + '"><small>Next →</small>' + esc(nx.title) + '</a></nav>' : '');
    tqRead.scrollIntoView(); if (ev) tqRead.focus({ preventScroll: true });
  };
  var tqDraw = function (items) {
    var list = (items || []).filter(function (t) { return t && t.approved === true && t.consent === true && /^[\w-]+$/.test(t.id || '') && t.title && (t.story || t.sections || t.video); });
    if (!list.length || JSON.stringify(list) === JSON.stringify(tq)) return;
    tq = list;
    if (tqGrid) {
      var has = function (k) { return tq.some(function (t) { return tqCat(t) === k; }); }, vids = tq.filter(tqVid).length;
      tqBar.innerHTML = [['all', 'Everything']].concat(vids && vids < tq.length ? [['written', 'Written'], ['video', 'Video']] : [], Object.keys(TQ).filter(has).map(function (k) { return [k, TQ[k]]; })).map(function (x) { return '<button type="button" data-f="' + x[0] + '" aria-pressed="false">' + x[1] + '</button>'; }).join('');
      tqGrid.innerHTML = tq.map(function (t) { var c = tqCat(t), v = tqVid(t); var p = tqPic(t); return '<a class="tq-feat' + (p ? ' has-pic' : '') + '" data-s data-c="' + c + '"' + (v ? ' data-v' : '') + ' href="#story-' + esc(t.id) + '">' + (p ? '<img src="' + esc(p) + '" alt="' + esc(tqWho(t)) + '" loading="lazy">' : '') + '<span class="tq-fq">' + (t.quote ? '“' + esc(t.quote) + '”' : esc(t.title)) + '</span><span class="tq-ft"><small>' + esc(TQ[c]) + '</small>' + (t.quote ? '<b>' + esc(t.title) + '</b>' : '') + '<span>' + esc(tqCut(t, 180)) + '</span><i>' + esc(tqWho(t)) + '</i><u>' + (v ? 'Watch and read the full story' : 'Read the full story') + '</u></span></a>'; }).join('') +
        '<a class="tq-tile tq-note" href="#share"><b>Your turn:</b><span>What has God done for you?</span><i>Share your story</i></a>';
      tqFilter('all'); tqRoute();
    }
    var h = d.querySelector('[data-tq-home]');
    if (h) {
      var pick = tq.slice(0, 5), pic = h.querySelector('[data-tq-pic]'), base = pic.innerHTML;
      h.querySelector('.tq-slides').innerHTML = pick.map(function (t) { return '<div class="tq-slide" data-slide data-pic="' + esc(tqPic(t)) + '"><blockquote>' + esc(tqCut(t, 170) || t.title) + '</blockquote><p class="tq-ref">' + esc(tqWho(t)) + ' <span>' + esc(TQ[tqCat(t)]) + '</span> <a href="testimonies.html#story-' + esc(t.id) + '">' + (tqVid(t) ? 'Watch' : 'Read') + ' the full story</a></p></div>'; }).join('');
      h.querySelector('[data-tq-note]').textContent = 'Every story is shared with permission.';
      h.addEventListener('slide', function (ev) { var s = pick[ev.detail], p = s && tqPic(s); pic.innerHTML = p ? '<img src="' + esc(p) + '" alt="' + esc(tqWho(s)) + '">' : base; });
      if (h.goTo) h.goTo(0);
    }
  };
  var tqSrc = d.querySelector('[data-tq-items]');
  if (tqBar) tqBar.addEventListener('click', function (ev) { var b = ev.target.closest('[data-f]'); if (b) tqFilter(b.getAttribute('data-f')); });
  if (tqSrc) { try { tqDraw(JSON.parse(tqSrc.textContent)); } catch (x) { /* keep the built page */ } }
  if (tqRead) {
    window.addEventListener('hashchange', tqRoute);
    var clip = function (s) { return navigator.clipboard ? navigator.clipboard.writeText(s) : Promise.reject(); };
    tqRead.addEventListener('click', function (ev) {
      if (!ev.target.closest('[data-tq-link]')) return;
      var out = tqRead.querySelector('.tq-pass span');
      clip(location.href).then(function () { out.textContent = 'Link copied.'; }, function () { out.textContent = location.href; });
    });
    d.addEventListener('click', function (ev) { var a = ev.target.closest('[data-theme]'); if (a) d.getElementById('t-cat').value = a.getAttribute('data-theme'); });
    var tf = d.querySelector('[data-tq-form]'), ts = tf.querySelector('.form-status');
    var say = function (c, m) { ts.className = 'form-status show ' + c; ts.innerHTML = m; };
    var letter = function () {
      var g = function (n) { return tf.elements[n].value.trim(); }, s = tf.elements.category;
      return 'Title: ' + g('title') + '\nTheme: ' + s.options[s.selectedIndex].text + '\nName: ' + (g('name') || 'Not given') + '\nShow as Anonymous: ' + (tf.elements.anonymous.checked ? 'Yes' : 'No') + '\nPermission to review and publish: ' + (tf.elements.consent.checked ? 'Yes' : 'No') + '\n\n' + g('message') + '\n';
    };
    tf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var bad = [].filter.call(tf.querySelectorAll('[required]'), function (el) { var ok = el.type === 'checkbox' ? el.checked : el.value.trim() !== ''; el.setAttribute('aria-invalid', String(!ok)); return !ok; });
      if (bad.length) { say('err', 'Please complete the highlighted fields.'); bad[0].focus(); return; }
      var to = tf.getAttribute('data-mail'), sub = encodeURIComponent('Testimony: ' + tf.elements.title.value.trim()), body = letter(), long = encodeURIComponent(body).length > 1700;
      var open = function (b) { location.href = 'mailto:' + to + '?subject=' + sub + '&body=' + encodeURIComponent(b.replace(/\n/g, '\r\n')); };
      var tail = ' <b>It is not sent until you press Send there.</b> If no email app opens, press “Copy my text” and send it to ' + esc(to) + '.';
      if (!long) { open(body); say('info', 'Your email app should now open with your testimony ready.' + tail); return; }
      clip(body).then(function () { open('My testimony is copied. Paste it here:\n\n'); say('info', 'Your testimony is long, so we copied it. Paste it into the email that opens.' + tail); },
        function () { say('info', 'Your testimony is too long to place in an email automatically. Please select and copy it, then send it to ' + esc(to) + '.'); });
    });
    tf.querySelector('[data-tq-copy]').addEventListener('click', function () {
      if (!tf.elements.message.value.trim()) { say('err', 'Write your testimony first.'); tf.elements.message.focus(); return; }
      clip(letter()).then(function () { say('info', 'Copied. Paste it into an email to ' + esc(tf.getAttribute('data-mail')) + '. Nothing has been sent yet.'); }, function () { say('err', 'Your browser did not allow copying. Please select the text and copy it yourself.'); });
    });
    tqRoute();
  }

  /* The Loop: four stages arrive one after another on the same arc. Photographs and words belong to one
     item, so they can never be out of step. There is no stage navigation, only one pause control. */
  var lp = d.querySelector('[data-loop]');
  if (lp) {
    var li = [].slice.call(lp.querySelectorAll('.lp-item')), lb = lp.querySelectorAll('.lp-meter i'), lh = lp.querySelector('.lp-hold');
    var HOLD = 4500, ln = 0, lt = 0, lSeen = false, lStop = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
    lp.style.setProperty('--lp-hold', HOLD + 'ms');
    var lReady = function (it) { return [].every.call(it.querySelectorAll('img'), function (x) { return x.complete || !x.offsetParent; }); };
    lp.addEventListener('error', function (e) { if (e.target.tagName === 'IMG') e.target.parentNode.style.display = 'none'; }, true); /* a photograph that fails is left out, never shown broken */
    var lGo = function (n) {
      var was = ln; ln = n;
      li.forEach(function (x, i) { if (i !== was) x.classList.remove('out'); });
      void li[n].offsetWidth; /* start from the arriving side */
      li[was].classList.remove('on'); li[was].classList.add('out');
      li[n].classList.add('on');
      [].forEach.call(lb, function (x, i) { x.classList.toggle('on', i === n); });
      lp.setAttribute('data-at', n);
    };
    var lPlan = function (wait) {
      clearTimeout(lt);
      var run = !lStop && lSeen && !d.hidden;
      lp.classList.toggle('playing', run);
      if (!run) return;
      lt = setTimeout(function () {
        var n = (ln + 1) % li.length;
        if (!lReady(li[n])) return lPlan(120); /* never turn to a photograph that has not arrived */
        lGo(n); lPlan(HOLD);
      }, wait);
    };
    var lLabel = function () { lh.setAttribute('aria-pressed', String(lStop)); };
    lLabel();
    lh.addEventListener('click', function () { lStop = !lStop; lLabel(); lPlan(lStop ? 0 : 300); });
    d.addEventListener('visibilitychange', function () { lPlan(HOLD); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (en) { var s = en[en.length - 1].isIntersecting; if (s !== lSeen) { lSeen = s; lPlan(HOLD); } }, { threshold: .25 }).observe(lp.querySelector('.lp-stage'));
      var lio = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { lio.disconnect(); lp.querySelectorAll('img').forEach(function (x) { x.loading = 'eager'; }); } }, { rootMargin: '900px 0px' });
      lio.observe(lp);
    } else { lSeen = true; lPlan(HOLD); }
  }

  /* Events page: calendar arrows, archive year and category filters */
  var cal = d.getElementById('ex-cols');
  if (cal) {
    var cb = d.querySelectorAll('[data-ex-cal]');
    var cSet = function () { cb[0].disabled = cal.scrollLeft < 4; cb[1].disabled = cal.scrollLeft > cal.scrollWidth - cal.clientWidth - 4; };
    /* open on the latest months, with the next confirmed event in view */
    var cEnd = function () { cal.scrollLeft = cal.scrollWidth; cSet(); };
    cEnd(); window.addEventListener('load', cEnd, { once: true });
    cal.addEventListener('scroll', cSet, { passive: true });
    var cw = cal.clientWidth;
    window.addEventListener('resize', function () { if (cal.clientWidth !== cw) { cw = cal.clientWidth; cEnd(); } });
    [].forEach.call(cb, function (b) { b.addEventListener('click', function () { cal.scrollBy({ left: +b.getAttribute('data-ex-cal') * cal.clientWidth * .8, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }); });
  }

  /* Events: an announced night leaves the list by itself once it has ended. */
  [].forEach.call(d.querySelectorAll('.ex-rows [data-until]'), function (x) { if (Date.parse(x.getAttribute('data-until')) <= Date.now()) x.hidden = true; });

  /* Watch and worship: pointing at a video shows a frame from that same video (fetched only then) */
  [].forEach.call(d.querySelectorAll('[data-watch] img[data-frame]'), function (im) {
    var a = im.src, b = im.getAttribute('data-frame'), fr = im.parentNode, pre;
    fr.addEventListener('pointerenter', function (ev) { if (ev.pointerType !== 'mouse') return; if (!pre) { pre = new Image(); pre.onload = function () { if (pre.naturalWidth > 130 && fr.matches(':hover')) im.src = b; pre.ok = pre.naturalWidth > 130; }; pre.src = b; } else if (pre.ok) im.src = b; });
    fr.addEventListener('pointerleave', function () { im.src = a; });
  });

  /* CMS hydration: when admin edits data/content.json on PHP hosting, dynamic regions refresh without a rebuild. */
  if (location.protocol !== 'file:' && d.querySelector('[data-cms]')) {
    fetch('data/content.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
      if (!c) return;
      var n = d.querySelector('[data-cms=notice]');
      if (n) { if (c.notice && c.notice.show) n.innerHTML = '<a href="' + esc(c.notice.link) + '">' + esc(c.notice.text) + ' →</a>'; else n.remove(); }
      if (c.testimonies) tqDraw(c.testimonies.items);
      var g = d.querySelector('[data-cms=giving]');
      if (g && c.giving && c.giving.verified && c.giving.mpesa_paybill) {
        // the same panel as numbers() in tools/give_page.py; numbers already printed on the page stay as they are
        if (!g.classList.contains('is-set')) {
          var row = function (c, k, v, b) { return '<div' + c + '><dt>' + k + '</dt><dd>' + esc(v) + '</dd><button type="button" data-gcopy="' + esc(v) + '">' + b + '</button></div>'; };
          g.outerHTML = '<div class="gp-mp is-set" data-cms="giving"><h3>Give your tithes and offerings by M-Pesa.</h3><div class="gp-nos"><dl>' + row(' class="n"', 'M-Pesa Paybill number', c.giving.mpesa_paybill, 'Copy number') + row('', 'Account', c.giving.mpesa_account, 'Copy account') + '</dl></div><ol><li><span>Open M-Pesa and choose <span class="nw">Lipa na M-Pesa</span>, then Pay Bill.</span></li><li>Enter the Paybill number, then type the account exactly as it is written here.</li><li>Enter the amount. Check the name M-Pesa shows you before you confirm.</li></ol><p class="gp-said" role="status"></p></div>';
        }
      }
      if (lib && c.videos && lib.querySelectorAll('.video').length !== c.videos.length) {
        var lab = { sermon: 'Message', worship: 'Worship', conference: 'Conference', story: 'Story', service: 'Sunday service', praise: 'Praise Express', special: 'Special service' };
        lib.innerHTML = c.videos.map(function (v) {
          var meta = [v.speaker, lab[v.category], v.published].filter(Boolean).join(' · ');
          return '<figure class="video" data-cat="' + esc(v.category) + '" data-title="' + esc((v.title + ' ' + (v.speaker || '')).toLowerCase()) + '"><div class="frame"><img src="https://i.ytimg.com/vi/' + esc(v.id) + '/hqdefault.jpg" alt="" width="480" height="360" loading="lazy"><button class="play" type="button" data-yt="' + esc(v.id) + '" aria-label="Play video: ' + esc(v.title) + '"></button></div><figcaption><b>' + esc(v.title) + '</b><small>' + esc(meta) + '</small></figcaption></figure>';
        }).join('');
      }
    }).catch(function () {});
  }

  // Contact: a visitor who comes from a ministry finds the first line of the message already written
  var about = { 'eagles': 'the Eagles', 'daughters-of-faith': 'the Daughters of Faith', 'youth-ablaze': 'Youth Ablaze', 'kingdom-kids': 'Kingdom Kids', 'evangelism': 'Evangelism', 'mission-and-discipleship': 'Mission and Discipleship (EDM)' }[(/[?&]about=([\w-]+)/.exec(location.search) || [])[1]], cm = document.getElementById('c-msg');
  if (about && cm && !cm.value) cm.value = 'Hello, I would like to know more about ' + about + '.\n';

  // Footer: the view settles and the mission is written into the circle as you reach it (complete at once with reduced motion)
  var st = document.querySelector('[data-ft-stage]');
  if (st && window.IntersectionObserver && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var fq = 0, fp = -1, fDraw = function () {
      fq = 0;
      var r = st.getBoundingClientRect(), v = innerHeight, end = Math.min(r.height * .72, v * .72);
      var n = Math.max(fp, Math.min(1, Math.max(0, (v - r.top - r.height * .22) / end)));
      if (n !== fp) { fp = n; st.style.setProperty('--p', n.toFixed(3)); }
      if (fp === 1) { removeEventListener('scroll', fAsk); fo.disconnect(); }
    }, fAsk = function () { if (!fq) fq = requestAnimationFrame(fDraw); };
    var fo = new IntersectionObserver(function (en) {
      if (en[en.length - 1].isIntersecting) { addEventListener('scroll', fAsk, { passive: true }); fAsk(); } else removeEventListener('scroll', fAsk);
    }, { rootMargin: '10% 0px' });
    st.style.setProperty('--p', 0); fo.observe(st);
  }

  // Come as you are: four photographs share one orbit. Each takes its turn to come close (large), by itself, by tap, or by dragging.
  var cy = document.querySelector('[data-cy]');
  if (cy) (function () {
    var os = [].slice.call(cy.querySelectorAll('.cy-o')), hold = cy.querySelector('.cy-hold'), still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 760px)'), mid = matchMedia('(max-width: 1100px)');
    // stops: x, y, diameter; then the two bends on the way to the next stop
    var WIDE = [[1065, 455, 830, 1065, 640, 830, 738], [690, 780, 190, 600, 807, 430, 890], [300, 890, 270, -200, 890, -420, 292], [400, 128, 190, 580, 92, 1065, 250]],
      MID = [[1065, 455, 830, 1065, 660, 850, 800], [735, 850, 170, 640, 885, 440, 955], [300, 955, 230, -200, 955, -420, 292], [400, 118, 180, 580, 82, 1065, 250]],
      TALL = [[66, 50, 86, 66, 74, 42, 98], [24, 93, 22, 12, 90, 5, 74], [5, 57, 29, 5, 40, 6, 16], [15, 14, 21, 28, 11, 66, 24]];
    var P = 0, raf = 0, timer = 0, seen = false, stop = still, rest = 5200, over = false;
    function draw() {
      var K = small.matches ? TALL : mid.matches ? MID : WIDE, best = 0, bd = 9;
      os.forEach(function (o, i) {
        var u = (((P - i) % 4) + 4) % 4, a = Math.floor(u) % 4, t = u - Math.floor(u), A = K[a], B = K[(a + 1) % 4], m = 1 - t;
        var g = a === 0 ? 1 - Math.pow(m, 2.7) : a === 3 ? Math.pow(t, 2.7) : t, dd = A[2] + (B[2] - A[2]) * g;
        o.style.setProperty('--x', (m * m * m * A[0] + 3 * m * m * t * A[3] + 3 * m * t * t * A[5] + t * t * t * B[0]).toFixed(2));
        o.style.setProperty('--y', (m * m * m * A[1] + 3 * m * m * t * A[4] + 3 * m * t * t * A[6] + t * t * t * B[1]).toFixed(2));
        o.style.setProperty('--d', dd.toFixed(2));
        o.style.zIndex = Math.round(10 - 9 * dd / K[0][2]);
        var near = Math.min(u, 4 - u); if (near < bd) { bd = near; best = i; }
      });
      os.forEach(function (o, i) { o.setAttribute('aria-pressed', i === best); });
    }
    function plan(ms) { clearTimeout(timer); if (!stop && seen && !over && !document.hidden) timer = setTimeout(function () { to(P + 1, 2100); }, ms || rest); }
    function to(end, ms) {
      cancelAnimationFrame(raf); clearTimeout(timer);
      if (still || !ms) { P = end; draw(); return plan(); }
      var from = P, t0 = 0;
      raf = requestAnimationFrame(function step(now) {
        t0 = t0 || now; var t = Math.min(1, (now - t0) / ms), k = t < .5 ? 4 * t * t * t : 1 - Math.pow(2 - 2 * t, 3) / 2;
        P = from + (end - from) * k; draw();
        if (t < 1) raf = requestAnimationFrame(step); else { P = ((Math.round(end) % 4) + 4) % 4; draw(); plan(); }
      });
    }
    var x0 = null, p0 = 0, moved = false;
    var set = cy.querySelector('.cy-set');
    set.addEventListener('pointerdown', function (ev) { if (ev.button) return; x0 = ev.clientX; p0 = P; moved = false; });
    addEventListener('pointermove', function (ev) {
      if (x0 === null) return; var dx = ev.clientX - x0;
      if (!moved && Math.abs(dx) > 8) { moved = true; cancelAnimationFrame(raf); clearTimeout(timer); cy.classList.add('drag'); }
      if (moved) { P = p0 - dx / (cy.clientWidth * .55); draw(); }
    });
    function drop() { if (x0 === null) return; x0 = null; cy.classList.remove('drag'); setTimeout(function () { moved = false; }, 0); if (moved) to(Math.abs(P - p0) > .14 ? (P > p0 ? Math.ceil(P) : Math.floor(P)) : Math.round(p0), 800); }
    addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
    os.forEach(function (o, i) {
      o.addEventListener('click', function () {
        if (moved) return;
        var u = (((P - i) % 4) + 4) % 4; if (Math.min(u, 4 - u) < .02) return;
        var d = u > 1.99 ? 4 - u : -u; to(Math.round(P + d), 1300 + 450 * Math.abs(d));
      });
    });
    set.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') { over = true; clearTimeout(timer); } });
    set.addEventListener('pointerleave', function () { over = false; plan(2200); });
    set.addEventListener('focusin', function () { if (set.querySelector(':focus-visible')) { over = true; clearTimeout(timer); } });
    set.addEventListener('focusout', function () { over = false; plan(); });
    hold.addEventListener('click', function () { stop = !stop; mark(); plan(900); });
    function mark() { hold.setAttribute('aria-pressed', stop); hold.setAttribute('aria-label', stop ? 'Let the photographs move' : 'Pause the moving photographs'); }
    if (still) hold.hidden = true;
    small.addEventListener('change', draw); mid.addEventListener('change', draw); document.addEventListener('visibilitychange', function () { plan(); });
    if (window.IntersectionObserver) new IntersectionObserver(function (en) { seen = en[en.length - 1].isIntersecting; plan(); }, { threshold: .3 }).observe(cy);
    draw(); if (!still) { P = -.3; to(0, 1500); }
  })();
  // The Loop: six photographs ride the ring as it turns. One number (rot, in degrees) places the photographs and turns the ring's colours, so they always agree.
  var lr = document.querySelector('[data-lr]');
  if (lr) (function () {
    var os = [].slice.call(lr.querySelectorAll('.lr-o')), band = lr.querySelector('.lr-band'), set = lr.querySelector('.lr-set'), hold = lr.querySelector('.lr-hold');
    var still = matchMedia('(prefers-reduced-motion: reduce)').matches, LEAD = 52, R = 305, PACE = 5;
    var A = os.map(function (o) { return +o.getAttribute('data-a'); }), D = os.map(function (o) { return +o.getAttribute('data-d'); });
    var rot = LEAD, v = 0, goal = null, last = 0, raf = 0, seen = true, stop = still, over = false, grip = null, moved = false, lead = -1;
    function draw() {
      var best = 0, bd = 999;
      os.forEach(function (o, i) {
        var t = (((A[i] + rot) % 360) + 360) % 360, off = Math.abs(((t - LEAD + 540) % 360) - 180), k = 1 + (off > 60 ? 0 : .05 * (1 + Math.cos(off * Math.PI / 60)));
        var r = R + (D[i] * k - 150) * .3, a = t * Math.PI / 180;
        o.style.setProperty('--x', (r * Math.sin(a)).toFixed(2)); o.style.setProperty('--y', (-r * Math.cos(a)).toFixed(2)); o.style.setProperty('--k', k.toFixed(4));
        if (off < bd) { bd = off; best = i; }
      });
      // the colours travel twice as fast as the photographs, so each one passes through every tone of the ring
      band.style.setProperty('--g', (rot * 2).toFixed(2));
      if (best !== lead) { lead = best; os.forEach(function (o, i) { o.setAttribute('aria-pressed', i === best); }); }
    }
    function step(now) {
      raf = 0; var dt = Math.min(.05, (now - (last || now)) / 1000); last = now;
      if (!grip) {
        if (goal !== null) { var g = goal - rot; rot += g * Math.min(1, dt * 3.4); v = 0; if (Math.abs(g) < .05) { rot = goal; goal = null; } }
        else { var want = stop || over ? 0 : PACE; v += (want - v) * Math.min(1, dt * 1.6); if (Math.abs(v) < .03 && !want) v = 0; rot += v * dt; }
        draw();
      }
      if (grip || goal !== null || v || !(stop || over)) ask(); else last = 0;
    }
    function ask() { if (!raf && seen && !document.hidden) raf = requestAnimationFrame(step); }
    function go(i) { goal = rot + ((((LEAD - A[i] - rot) % 360) + 540) % 360) - 180; if (still) { rot = goal; goal = null; draw(); } else ask(); }
    function angle(ev) { var b = set.getBoundingClientRect(); return Math.atan2(ev.clientY - b.top, ev.clientX - b.left) * 180 / Math.PI; }
    set.addEventListener('pointerdown', function (ev) { if (ev.button) return; grip = { a: angle(ev), x: ev.clientX, y: ev.clientY, t: performance.now() }; moved = false; });
    addEventListener('pointermove', function (ev) {
      if (!grip) return;
      if (!moved && Math.hypot(ev.clientX - grip.x, ev.clientY - grip.y) > 7) { moved = true; goal = null; lr.classList.add('drag'); grip.a = angle(ev); }
      if (!moved) return;
      var a = angle(ev), d = ((a - grip.a + 540) % 360) - 180, n = performance.now(), dt = Math.max(8, n - grip.t);
      grip.a = a; grip.t = n; rot += d; v = Math.max(-140, Math.min(140, v * .6 + d / dt * 1000 * .4)); draw();
    });
    function drop() { if (!grip) return; if (performance.now() - grip.t > 90 || still) v = 0; grip = null; lr.classList.remove('drag'); setTimeout(function () { moved = false; }, 0); ask(); }
    addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
    os.forEach(function (o, i) { o.addEventListener('click', function () { if (!moved) go(i); }); });
    set.addEventListener('keydown', function (ev) {
      var d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[ev.key], i = os.indexOf(document.activeElement);
      if (!d || i < 0) return; ev.preventDefault(); i = (i + d + os.length) % os.length; os[i].focus(); go(i);
    });
    set.addEventListener('pointerover', function (ev) { if (ev.pointerType === 'mouse') over = true; });
    set.addEventListener('pointerout', function (ev) { if (ev.pointerType === 'mouse' && !set.contains(ev.relatedTarget)) { over = false; ask(); } });
    set.addEventListener('focusin', function () { if (set.querySelector(':focus-visible')) over = true; });
    set.addEventListener('focusout', function () { over = false; ask(); });
    hold.addEventListener('click', function () { stop = !stop; hold.setAttribute('aria-pressed', stop); hold.setAttribute('aria-label', stop ? 'Let the ring turn' : 'Pause the ring'); ask(); });
    if (still) hold.hidden = true;
    document.addEventListener('visibilitychange', function () { last = 0; ask(); });
    if (window.IntersectionObserver) new IntersectionObserver(function (en) { seen = en[en.length - 1].isIntersecting; last = 0; ask(); }).observe(lr);
    draw(); if (!still) ask();
  })();

  // The Loop's journey: scrolling drives each scene (--p). The page itself always scrolls normally; nothing is trapped.
  var jw = document.querySelector('[data-journey]');
  if (jw) (function () {
    var hands = [].slice.call(jw.querySelectorAll('.lj-hands button'));
    hands.forEach(function (b) {
      var open = function () { hands.forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); };
      b.addEventListener('click', open);
      b.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') open(); });
    });
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var els = [].slice.call(jw.querySelectorAll('[data-lj]')), small = matchMedia('(max-width: 760px)'), low = matchMedia('(max-height: 479px)'), q = 0;
    var track = jw.querySelector('[data-lj=track]'), len = 0;
    function size() {
      
      jw.classList.toggle('lj-on', !low.matches); jw.style.setProperty('--hd', document.querySelector('.site-header').offsetHeight + 'px');
      len = small.matches || low.matches ? 0 : Math.max(0, track.querySelector('.lj-track').offsetWidth - document.documentElement.clientWidth);
      track.style.setProperty('--len', len + 'px');
      if (len) track.style.setProperty('--run', 'calc(100svh + ' + Math.round(len * .9) + 'px)'); else track.style.removeProperty('--run');
      ask();
    }
    function draw() {
      q = 0; var h = innerHeight;
      els.forEach(function (el) {
        var r = el.getBoundingClientRect(), m = el.getAttribute('data-lj'), p;
        if (r.bottom < -h || r.top > 2 * h) { if (r.top > 2 * h && !el._p) return; }
        if (low.matches) p = 1;
        else if (m === 'in' || (m === 'track' && small.matches)) p = m === 'in' ? (h - r.top) / Math.min(h * .85, r.height * .6 + h * .3) : (h * .7 - r.top) / r.height;
        else p = -r.top / (r.height - h) / (m === 'pin' ? .8 : 1);
        p = Math.max(0, Math.min(1, p)); if (m === 'pin') p = p * p * (3 - 2 * p);
        p = p.toFixed(4); if (p !== el._p) { el._p = p; el.style.setProperty('--p', p); }
      });
    }
    function ask() { if (!q) q = requestAnimationFrame(draw); }
    // tabbing to a link further along the stem scrolls the page to where that link is on screen
    track.addEventListener('focusin', function (ev) {
      if (!len || !ev.target.matches(':focus-visible')) return;
      var x = ev.target.getBoundingClientRect(), w = document.documentElement.clientWidth; if (x.left > 20 && x.right < w - 20) return;
      var t = track.getBoundingClientRect(), now = +track._p || 0, p = Math.max(0, Math.min(1, now + (x.right - w * .8) / len));
      scrollTo({ top: scrollY + t.top + p * (t.height - innerHeight), behavior: 'instant' });
    });
    size(); draw(); addEventListener('scroll', ask, { passive: true }); addEventListener('resize', size);
  })();
})();
