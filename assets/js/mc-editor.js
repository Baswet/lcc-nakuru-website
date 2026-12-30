/* The page editor: sections on the left, their words and pictures in the middle, the real page on the right.
   Everything is kept in one document of changes; it is saved as a draft while you work and reaches the website only with Publish. */
(function () {
  var d = document, MC = window.MC, ed = d.getElementById('ed'); if (!ed) return;
  var slug = ed.getAttribute('data-page'), D, doc, now = '', wide = 1280, timer, saving = null, dirty = false, L = ed.querySelector('.ed-l'), F = ed.querySelector('.ed-f'), V = ed.querySelector('.ed-v'), S = ed.querySelector('.ed-s'), A = ed.querySelector('.ed-a');
  var el = function (t, a, k) { var e = d.createElement(t); Object.keys(a || {}).forEach(function (x) { var v = a[x]; if (v === undefined || v === null || v === false) return; if (x === 'text') e.textContent = v; else if (x === 'html') e.innerHTML = v; else if (x.slice(0, 2) === 'on') e[x] = v; else e.setAttribute(x, v === true ? '' : v); }); [].concat(k || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? d.createTextNode(c) : c); }); return e; };
  var words = function (h) { var x = el('div', { html: h }); return x.textContent.replace(/◆/g, '').replace(/\s+/g, ' ').trim(); }, cut = function (s, n) { return s.length > n ? s.slice(0, n - 1).trim() + '…' : s; }, uid = 0;
  var say = function (t, bad) { S.textContent = t; S.className = 'ed-s' + (bad ? ' bad' : ''); };
  MC.busy = function () { return dirty; };

  // ---------- saving
  var obj = function (o, k) { if (!o[k] || Array.isArray(o[k])) o[k] = {}; return o[k]; };
  var changed = function (soon) { dirty = true; say('Saving your draft…'); clearTimeout(timer); timer = setTimeout(save, soon ? 150 : 900); };
  function save() {
    clearTimeout(timer); if (saving) return saving.then(save); if (!dirty) return Promise.resolve(); dirty = false;
    saving = MC.post('save', { p: slug, rev: D.rev, doc: JSON.stringify(doc) }).then(function (j) { saving = null; D.rev = j.rev; D.changed = j.changed; if (!dirty) { status(); show(); } }, function (e) { saving = null; dirty = true; say(e.message, true); if (e.code === 409) { A.appendChild(el('button', { 'class': 'alt', type: 'button', text: 'Load it again', onclick: function () { dirty = false; location.reload(); } })); } throw e; });
    return saving;
  }
  var status = function () { say(D.status === 'draft' ? 'A draft. Not on the website yet.' : D.changed ? 'Draft saved. The website still shows the earlier version.' : D.status === 'unpublished' ? 'Taken off the website.' : 'On the website, up to date.'); var p = A.querySelector('[data-pub]'); if (p) p.disabled = !D.changed && D.status === 'published'; };
  var act = function (what, x, ok) { save().then(function () { return MC.post(what, Object.assign({ p: slug, rev: D.rev }, x || {})); }).then(ok || function () { location.reload(); }, function (e) { say(e.message, true); }); };

  // ---------- preview: the new page is loaded behind the old one, then takes its place
  var frame = V.querySelector('iframe'), next = null;
  var fit = function (f) { var k = Math.min(1, V.clientWidth / wide) || 1; f.style.width = wide + 'px'; f.style.height = V.clientHeight / k + 'px'; f.style.transform = 'scale(' + k + ')'; f.style.marginLeft = -wide * k / 2 + 'px'; };
  function show(first) {
    if (next) next.remove(); var y = 0; try { y = frame.contentWindow.scrollY; } catch (e) { /* nothing yet */ }
    var f = next = el('iframe', { title: 'Preview of the page', src: './?view=preview&p=' + encodeURIComponent(slug) + '&t=' + Date.now() }); f.style.opacity = 0; f.style.pointerEvents = 'none'; V.appendChild(f); fit(f);
    f.onload = function () { if (f !== next) return; try { f.contentWindow.scrollTo({ top: y, behavior: 'instant' }); } catch (e) { /* keep the top */ } var old = frame; frame = f; next = null; f.style.opacity = 1; f.style.pointerEvents = ''; setTimeout(function () { old.remove(); }, 220); mark(first); };
  }
  function mark(go) { var w; try { w = frame.contentDocument; } catch (e) { return; } if (!w) return; [].forEach.call(w.querySelectorAll('.mc-on'), function (x) { x.classList.remove('mc-on'); }); var s = w.querySelector('[data-mcs="' + now + '"]'); if (s) { s.classList.add('mc-on'); if (go) frame.contentWindow.scrollTo({ top: s.getBoundingClientRect().top + frame.contentWindow.scrollY - 70, behavior: 'instant' }); } else if (slug === '_footer') frame.contentWindow.scrollTo({ top: 1e6, behavior: 'instant' }); }
  addEventListener('resize', function () { fit(frame); });
  [].forEach.call(ed.querySelectorAll('[data-w]'), function (b) { b.onclick = function () { wide = +b.getAttribute('data-w'); [].forEach.call(ed.querySelectorAll('[data-w]'), function (x) { x.setAttribute('aria-pressed', x === b); }); fit(frame); setTimeout(function () { mark(true); }, 80); }; });
  addEventListener('message', function (e) { if (e.origin !== location.origin || e.source !== frame.contentWindow || !e.data || e.data.mc !== 'pick') return; var s = find(e.data.s); if (!s) return; if (now !== s.key) open(s.key, true); tab('f'); for (var i = 0; i < e.data.k.length; i++) { var x = F.querySelector('[data-f="' + e.data.k[i].replace(/"/g, '') + '"]'); if (x) { for (var p = x; p && p !== F; p = p.parentNode) if (p.tagName === 'DETAILS') p.open = true; F.scrollTop += x.getBoundingClientRect().top - F.getBoundingClientRect().top - 90; x.classList.remove('hit'); void x.offsetWidth; x.classList.add('hit'); var i2 = x.querySelector('.rt,input,textarea,button'); if (i2) i2.focus({ preventScroll: true }); break; } } });

  // ---------- fields
  var find = function (k) { return D.sections.filter(function (s) { return s.key === k; })[0]; };
  var put = function (s, k, v) { var I = obj(obj(obj(doc, 'sec'), s), 'items'); if (v === null) delete I[k]; else I[k] = v; tidy(s); changed(); };
  var tidy = function (s) { var x = doc.sec[s]; ['items', 'lists'].forEach(function (p) { if (x[p] && !Object.keys(x[p]).length) delete x[p]; }); if (!x.hide) delete x.hide; if (!Object.keys(x).length) delete doc.sec[s]; };
  var clean = function (r) { return r.innerHTML.replace(/&nbsp;/g, ' ').replace(/ contenteditable="false"/g, '').replace(/\s+/g, ' ').replace(/(<br>)+$/, '').trim(); };
  function rich(label, html, was, cb) {
    var id = 'r' + (++uid), r = el('div', { 'class': 'rt' + (/eading/.test(label) ? ' h' : ''), contenteditable: 'true', role: 'textbox', 'aria-multiline': 'true', 'aria-labelledby': id, html: html }), base = clean(el('div', { html: was })), un = el('button', { type: 'button', 'class': 'link undo', text: 'Put back the original words' });
    var tell = function () { var v = clean(r), same = v === base; un.hidden = same; cb(same ? null : r.innerHTML.replace(/(<br>)+$/, '')); };
    r.addEventListener('input', tell); r.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); d.execCommand('insertLineBreak'); } });
    r.addEventListener('paste', function (e) { e.preventDefault(); d.execCommand('insertText', false, e.clipboardData.getData('text/plain').replace(/\s+/g, ' ')); }); r.addEventListener('drop', function (e) { e.preventDefault(); });
    un.hidden = clean(r) === base; un.onclick = function () { r.innerHTML = was; tell(); };
    var b = function (t, c) { return el('button', { type: 'button', text: t, onmousedown: function (e) { e.preventDefault(); }, onclick: function () { r.focus(); if (c === 'link') { var u = prompt('Where should the words you selected lead? For example visit.html or https://…'); if (u) { if (!/^(https:\/\/|http:\/\/|mailto:|tel:|[a-z0-9-]+\.html)/i.test(u)) { say('A link looks like visit.html or starts with https://.', true); return; } d.execCommand('createLink', false, u); } } else d.execCommand(c); tell(); } }); };
    return [el('label', { id: id, text: label }), r, el('div', { 'class': 'rt-b' }, /eading|Button/.test(label) ? [] : [b('Bold', 'bold'), b('Italic', 'italic'), b('Link', 'link')]), un];
  }
  function photo(label, src, cb, clear) { var im = el('div', { 'class': 'ph-s' }), draw = function () { im.innerHTML = ''; im.appendChild(src ? el('img', { src: /^https?:/.test(src) ? src : '../' + src, alt: '' }) : el('span', { text: 'No picture chosen' })); if (rm) rm.hidden = !src; }, rm = clear ? el('button', { type: 'button', 'class': 'link', text: 'Remove', onclick: function () { src = ''; draw(); cb({ src: '', alt: '' }); } }) : null; draw(); return el('div', { 'class': 'ph' }, [el('b', { text: label }), im, el('p', {}, [D.can.media ? el('button', { type: 'button', 'class': 'alt', text: src ? 'Replace the picture' : 'Choose a picture', onclick: function () { MC.pick(function (r) { src = r.src; draw(); cb(r); }); } }) : el('small', { text: 'Ask someone with access to the Media Library to change this picture.' }), rm])]); }
  function line(label, v, cb, a, hint) { var i = el('input', Object.assign({ type: 'text', value: v || '' }, a || {})); i.addEventListener('input', function () { cb(i.value); }); return el('label', { 'class': 'f' }, [label, i, hint ? el('small', { text: hint }) : null]); }
  function select(label, o, v, cb) { var s = el('select', {}, Object.keys(o).map(function (k) { return el('option', { value: k, text: o[k], selected: k === String(v) }); })); s.onchange = function () { cb(s.value); }; return el('label', { 'class': 'f' }, [label, s]); }
  function link(label, v, cb) {
    var o = { '': 'Choose…' }, own = function (x) { return x.replace(/#.*$/, ''); }; Object.keys(D.pages).forEach(function (k) { o[k + '.html'] = D.pages[k]; }); o['*'] = 'Another address, a phone or an email'; var known = v && o[v], box = el('div'), i = line('Address', v, function (x) { cb(x.trim()); }, { placeholder: 'https://… or tel:+254… or mailto:…' }, own(v || '') in o && /#/.test(v) ? 'This leads to one part of the page “' + o[own(v)] + '”.' : ''); i.hidden = !v || !!known;
    box.appendChild(select(label, o, v ? (known ? v : '*') : '', function (x) { i.hidden = x !== '*'; if (x !== '*') cb(x); else i.querySelector('input').focus(); })); box.appendChild(i); return box;
  }
  function field(s, f, pre) {
    if (f.t === 'list') return list(s, f, pre); var b = el('div', { 'class': 'fl', 'data-f': f.k }), kids = [];
    if (f.t === 'text') kids = rich(f.label, f.v, f.was, function (v) { f.v = v === null ? f.was : v; put(s, f.k, v === null ? null : { html: v }); });
    if (f.t === 'img' || f.t === 'bg') { var c = { src: f.v.src, alt: f.v.alt || '' }, alt, send = function () { var o = {}; if (c.src !== f.was.src) o.src = c.src; if (f.t === 'img' && c.alt !== f.was.alt) o.alt = c.alt; f.v = { src: c.src, alt: c.alt }; put(s, f.k, Object.keys(o).length ? o : null); }; kids = [photo(f.label, c.src, function (r) { c.src = r.src; if (f.t === 'img') { c.alt = r.alt; alt.querySelector('input').value = r.alt; if (!r.alt) alt.querySelector('input').focus(); } send(); })]; if (f.t === 'img') { alt = line('What it shows', c.alt, function (v) { c.alt = v; send(); }, { maxlength: 300 }, 'Read aloud to people who cannot see it.'); kids.push(alt); } }
    if (f.t === 'link') kids = [link(f.of ? '“' + f.of + '” leads to' : 'Leads to', f.v, function (v) { f.v = v; put(s, f.k, v === f.was ? null : { href: v }); })];
    if (f.t === 'video') kids = [line('YouTube link', f.v ? 'https://www.youtube.com/watch?v=' + f.v : '', function (v) { put(s, f.k, v ? { id: v } : null); })];
    kids.forEach(function (k) { if (k) b.appendChild(k); }); return b;
  }
  var clone = function (fs, from, to) { return fs.map(function (f) { var c = JSON.parse(JSON.stringify(f)); c.k = to + f.k.slice(from.length); if (c.t === 'list') { var r = {}; for (var i = 0; i < c.n; i++) r[i] = clone(f.rows[i] || [], from, to); c.rows = r; c.order = Object.keys(r); } else { c.v = JSON.parse(JSON.stringify(c.was)); c.set = false; } return c; }); };
  function list(s, f, pre) {
    var ul = el('ul', { 'class': 'ls', 'data-f': f.k });
    var store = function () { var X = obj(obj(obj(doc, 'sec'), s), 'lists'), base = []; for (var i = 0; i < f.n; i++) base.push(String(i)); if (base.join() === f.order.join()) delete X[f.k]; else X[f.k] = { order: f.order.slice() }; tidy(s); changed(true); draw(); };
    var name = function (r) { var n = ''; (f.rows[r] || []).some(function go(x) { if (x.t === 'text') n = words(x.v); else if (x.t === 'img') n = x.v.alt; else if (x.t === 'list') x.order.some(function (q) { return (x.rows[q] || []).some(go); }); return n; }); return cut(n || ((f.rows[r] || []).some(function (x) { return x.t === 'img' || x.t === 'bg'; }) ? 'Photograph ' : 'Item ') + (f.order.indexOf(r) + 1), 64); };
    var btn = function (t, fn) { return el('button', { type: 'button', 'class': 'link', text: t, onclick: fn }); };
    function draw(opened) {
      ul.innerHTML = '';
      f.order.forEach(function (r, i) {
        var fs = f.rows[r] || [], p = /\+/.test(r) ? f.k + '+' + r.split('+')[1] + '.' : pre, det = el('details', { open: opened === r || f.order.length === 1 }, [el('summary', { text: name(r) })]), inn = el('div', { 'class': 'in' }), made = false, fill = function () { if (made) return; made = true; fs.forEach(function (x) { inn.appendChild(field(s, x, p)); });
          var move = function (n) { f.order.splice(i, 1); f.order.splice(i + n, 0, r); store(); };
          inn.appendChild(el('div', { 'class': 'ed-t' }, [i ? btn('Move up', function () { move(-1); }) : null, i < f.order.length - 1 ? btn('Move down', function () { move(1); }) : null, btn('Add another like this', function () { var b = r.split('+')[0], n = 1; Object.keys(f.rows).forEach(function (q) { var m = /\+(\d+)$/.exec(q); if (m) n = Math.max(n, +m[1] + 1); }); var k = b + '+' + n; f.rows[k] = clone(f.rows[b], pre, f.k + '+' + n + '.'); f.order.splice(i + 1, 0, k); store(); draw(k); }), f.order.length > 1 ? btn('Remove', function () { f.order.splice(i, 1); store(); }) : null])); };
        fill(); det.appendChild(inn); ul.appendChild(el('li', {}, [det]));
      });
      var gone = []; for (var i = 0; i < f.n; i++) if (f.order.indexOf(String(i)) < 0) gone.push(String(i));
      if (gone.length) ul.appendChild(btn(gone.length === 1 ? 'Bring back “' + name(gone[0]) + '”' : 'Bring back the ' + gone.length + ' that were removed', function () { f.order = f.order.concat(gone); store(); }));
    }
    draw(); return ul;
  }
  function blockFields(k) {
    var b = doc.blocks[k], T = D.types[b.type][2], set = function (n, soon) { return function (v) { b[n] = v; if (n === 'title') { find(k).label = v || D.types[b.type][0]; sections(); } changed(soon); }; };
    return Object.keys(T).map(function (n) {
      var f = T[n], v = b[n] || '';
      if (f[1] === 'text') { var t = el('textarea', { rows: 6 }); t.value = v; t.addEventListener('input', function () { set(n)(t.value); }); return el('label', { 'class': 'f' }, [f[0], t, el('small', { text: 'An empty line starts a new paragraph. Start lines with a dash to make a list.' })]); }
      if (f[1] === 'photo') return photo(f[0], v, function (r) { b[n] = r.src; if ('alt' in T) { b.alt = r.alt; var a = F.querySelector('[data-alt]'); if (a) a.value = r.alt; } changed(true); }, true);
      if (n === 'look') return el('fieldset', { style: 'border:0;padding:0;margin:0 0 16px' }, [el('legend', { style: 'font-weight:600;padding:0', text: f[0] }), el('div', { 'class': 'sw' }, Object.keys(f[2]).map(function (o) { var i = el('input', { type: 'radio', name: 'look', value: o, checked: (v || 'light') === o }); i.onchange = function () { set(n, true)(o); }; return el('label', {}, [i, el('i', { style: 'background:' + { light: '#fff', blue: '#dce2fa', navy: '#060555', red: '#cc1b2d' }[o] }), f[2][o]]); }))]);
      if (f[1] === 'choice') return select(f[0], f[2], v || Object.keys(f[2])[0], set(n, true));
      if (f[1] === 'link') return link(f[0], v, set(n));
      if (f[1] === 'event' || f[1] === 'testimony') { var o = f[1] === 'event' ? D.events : D.stories, x = { '': Object.keys(o).length ? 'Choose…' : 'Nothing is published yet' }; Object.keys(o).forEach(function (q) { x[q] = o[q]; }); return select(f[0], x, v, set(n, true)); }
      if (f[1] === 'photos') { var ul = el('ul', { 'class': 'ls' }), P = b[n] = b[n] || [], draw = function () { ul.innerHTML = ''; P.forEach(function (p, i) { var mv = function (q) { return el('button', { type: 'button', 'class': 'link', text: q < 0 ? 'Move up' : 'Move down', onclick: function () { P.splice(i, 1); P.splice(i + q, 0, p); draw(); changed(true); } }); }; ul.appendChild(el('li', {}, [el('div', { 'class': 'in' }, [photo('Photograph ' + (i + 1), p.src, function (r) { p.src = r.src; p.alt = r.alt; draw(); changed(true); }), line('What it shows', p.alt, function (t) { p.alt = t; changed(); }), line('Caption', p.cap, function (t) { p.cap = t; changed(); }), el('div', { 'class': 'ed-t' }, [i ? mv(-1) : null, i < P.length - 1 ? mv(1) : null, el('button', { type: 'button', 'class': 'link', text: 'Remove', onclick: function () { P.splice(i, 1); draw(); changed(true); } })])])])); }); if (P.length < 12) ul.appendChild(el('button', { type: 'button', 'class': 'alt', text: 'Add a photograph', onclick: function () { MC.pick(function (r) { P.push({ src: r.src, alt: r.alt, cap: '' }); draw(); changed(true); }); } })); }; draw(); return el('div', {}, [el('b', { text: f[0] }), ul]); }
      return line(f[0], v, set(n), { maxlength: 300, 'data-alt': n === 'alt' ? '' : null, placeholder: f[1] === 'video' ? 'https://www.youtube.com/watch?v=…' : null });
    });
  }

  // ---------- sections
  var order = function () { doc.order = D.sections.map(function (s) { return s.key; }); };
  var canPass = function (a, b) { return a && b && (a.block || b.block || a.g === b.g); };
  var move = function (from, to) { var x = D.sections.splice(from, 1)[0]; D.sections.splice(to, 0, x); order(); sections(); changed(true); };
  function sections() {
    L.innerHTML = ''; var ul = el('ul'), held = -1;
    D.sections.forEach(function (s, i) {
      var li = el('li', { 'class': (s.key === now ? 'on' : '') + (s.hide ? ' is-off' : ''), draggable: D.whole && slug !== '_footer' ? 'true' : null }, [el('button', { type: 'button', text: cut(s.label, 60), 'aria-current': s.key === now ? 'true' : null, onclick: function () { open(s.key); tab('f'); } })]);
      li.ondragstart = function (e) { held = i; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', s.key); li.classList.add('drag'); }; li.ondragend = function () { held = -1; sections(); };
      var ok = function () { if (held < 0 || held === i) return false; var a = Math.min(held, i), b = Math.max(held, i); for (var q = a; q <= b; q++) if (q !== held && !canPass(D.sections[held], D.sections[q])) return false; return true; };
      li.ondragover = function (e) { if (ok()) { e.preventDefault(); li.classList.add('over'); } }; li.ondragleave = function () { li.classList.remove('over'); }; li.ondrop = function (e) { e.preventDefault(); if (ok()) move(held, i); }; ul.appendChild(li);
    });
    L.appendChild(ul); if (D.whole && slug !== '_footer') L.appendChild(el('button', { type: 'button', 'class': 'alt add', text: 'Add a section', onclick: kinds }));
  }
  function open(k, still) {
    var s = find(k); if (!s) return; now = k; sections(); F.innerHTML = ''; F.scrollTop = 0; var i = D.sections.indexOf(s), t = [], b = function (x, fn) { t.push(el('button', { type: 'button', 'class': 'link', text: x, onclick: fn })); };
    if (D.whole && slug !== '_footer') {
      if (canPass(s, D.sections[i - 1])) b('Move up', function () { move(i, i - 1); open(k); }); if (canPass(s, D.sections[i + 1])) b('Move down', function () { move(i, i + 1); open(k); });
      b(s.hide ? 'Show it again' : 'Hide it', function () { s.hide = !s.hide; if (s.block) { if (s.hide) doc.blocks[k].hide = true; else delete doc.blocks[k].hide; } else { obj(obj(doc, 'sec'), k).hide = s.hide; tidy(k); } changed(true); open(k, true); });
      if (s.block) b('Delete it', function () { if (!confirm('Delete the section “' + s.label + '”?')) return; delete doc.blocks[k]; D.sections.splice(i, 1); order(); changed(true); sections(); if (D.sections.length) open(D.sections[Math.max(0, i - 1)].key); else F.innerHTML = ''; });
    }
    F.appendChild(el('h2', { text: s.label })); if (t.length) F.appendChild(el('div', { 'class': 'ed-t' }, t)); if (s.hide) F.appendChild(el('p', { 'class': 'ed-n', text: 'This section is hidden. Visitors will not see it once you publish.' }));
    if (s['else']) F.appendChild(el('p', { 'class': 'ed-n' }, [s['else'][1] + ' ', el('a', { href: s['else'][0].indexOf('=') > -1 ? './?go=' + s['else'][0] : './?go=' + s['else'][0], text: 'Open it' })]));
    (s.block ? blockFields(k) : (s.fields || []).map(function (f) { return field(k, f, ''); })).forEach(function (x) { F.appendChild(x); });
    if (!s.block && !(s.fields || []).length) F.appendChild(el('p', { 'class': 'hint', text: 'Nothing in this section can be changed here.' })); if (!still) mark(true); else mark();
  }
  function box(title, inner) { var x = el('dialog', { 'class': 'kinds', 'aria-label': title }, [el('div', { 'class': 'lib-t' }, [el('h2', { text: title }), el('button', { type: 'button', 'class': 'link', text: 'Close', onclick: function () { x.close(); } })])].concat(inner)); x.onclose = function () { x.remove(); }; d.body.appendChild(x); x.showModal(); return x; }
  function add(type) { var k = type + '-' + Math.random().toString(36).slice(2, 8), i = now ? D.sections.indexOf(find(now)) + 1 : D.sections.length; obj(doc, 'blocks')[k] = { type: type, look: 'light' }; D.sections.splice(i, 0, { key: k, label: D.types[type][0], block: 1 }); order(); open(k, true); tab('f'); changed(true); var f = F.querySelector('input,textarea,select'); if (f) f.focus(); save().then(function () { var go = function () { if (next) return setTimeout(go, 200); mark(true); }; go(); }, function () {}); }
  function kinds() { var x = box('Add a section', [el('p', { 'class': 'hint', text: now ? 'It is placed after “' + cut(find(now).label, 50) + '”. You can move it.' : 'You can move it afterwards.' }), el('ul', {}, Object.keys(D.types).filter(function (t) { return t !== 'opening'; }).map(function (t) { return el('li', {}, [el('button', { type: 'button', onclick: function () { x.close(); add(t); } }, [el('b', { text: D.types[t][0] }), D.types[t][1]])]); }))]); }
  function meta() { var m = obj(doc, 'meta'), set = function (k, was) { return function (v) { if (v === was) delete m[k]; else m[k] = v; changed(); }; }; box('How the page appears in Google and when shared', [line('Title', m.title || D.meta.title, set('title', D.meta.title), { maxlength: 120 }), line('Description', m.desc || D.meta.desc, set('desc', D.meta.desc), { maxlength: 300 }, 'One or two sentences. Saved as part of the draft.')]); }
  function past() { box('Earlier versions', [D.versions.length ? el('ul', { 'class': 'plain' }, D.versions.map(function (v, i) { return el('li', {}, [el('span', {}, [v.at, el('small', { text: ' ' + v.by + (v.note ? ', ' + v.note : '') + (i === 0 ? ', on the website now' : '') })]), el('span', { style: 'display:flex;gap:14px;align-items:center' }, [el('a', { href: './?view=preview&plain=1&p=' + slug + '&v=' + v.id, target: '_blank', rel: 'noopener', text: 'Look at it' }), i ? el('button', { type: 'button', 'class': 'alt', text: 'Bring it back', onclick: function () { act('version', { v: v.id }); } }) : null])]); })) : el('p', { text: 'Nothing has been published from here yet. The first version is kept when you publish.' }), el('p', { 'class': 'hint', text: 'Bringing a version back makes it your draft. The website changes when you publish.' })]); }

  // ---------- start
  var tab = function (t) { ed.setAttribute('data-now', t); [].forEach.call(J.children, function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-j') === t); }); if (t === 'p') { fit(frame); if (next) fit(next); setTimeout(function () { mark(true); }, 60); } };
  var J = el('div', { 'class': 'ed-j' }, [['l', 'Sections'], ['f', 'Edit'], ['p', 'Preview']].map(function (x) { return el('button', { type: 'button', 'data-j': x[0], text: x[1], onclick: function () { tab(x[0]); } }); })); ed.insertBefore(J, L); tab('l');
  fetch('./?api=page&p=' + encodeURIComponent(slug), { credentials: 'same-origin' }).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); return j; }); }).then(function (j) {
    D = j; doc = Array.isArray(D.doc) ? {} : D.doc; ['blocks', 'sec', 'meta'].forEach(function (k) { if (Array.isArray(doc[k])) doc[k] = {}; });
    var more = [], b = function (t, fn) { more.push(el('button', { type: 'button', 'class': 'link', text: t, onclick: function () { this.closest('details').open = false; fn(); } })); };
    if (D.whole && slug !== '_footer') b('Google title and description', meta); if (D.whole) b('Earlier versions', past); if (D.changed && D.status !== 'draft') b('Throw this draft away', function () { if (confirm('Throw away every change that is not published?')) { dirty = false; act('drop'); } });
    if (D.can.close && D.status === 'published') b('Take the page off the website', function () { if (confirm('Take “' + D.title + '” off the website? Visitors who follow old links will be told the page is closed. You can put it back at any time.')) act('close'); }); if (D.can.close && D.status === 'unpublished') b('Put the page back on the website', function () { act('open'); }); if (D.can.close && D.own) b('Delete the page', function () { if (confirm('Delete “' + D.title + '” for good, with its earlier versions?')) { dirty = false; act('remove', {}, function () { location.href = './?go=pages'; }); } });
    A.appendChild(el('a', { 'class': 'btn alt', href: './?view=preview&plain=1&p=' + slug, target: '_blank', rel: 'noopener', text: 'Preview' }));
    A.appendChild(el('button', { type: 'button', 'class': 'alt', text: 'Save draft', onclick: function () { dirty = true; save().then(function () { say('Draft saved.'); }, function () {}); } }));
    if (D.can.publish) A.appendChild(el('button', { type: 'button', 'data-pub': true, text: 'Publish', onclick: function (e) { var p = e.target; p.disabled = true; say('Publishing…'); if (!D.changed && D.status === 'draft') { /* first publish */ } act('publish', {}, function (r) { D.changed = false; D.status = 'published'; fetch('./?api=page&p=' + slug, { credentials: 'same-origin' }).then(function (q) { return q.json(); }).then(function (n) { D.rev = n.rev; D.versions = n.versions; status(); say(r.say); }); }); } }));
    if (more.length) A.appendChild(el('details', { 'class': 'ed-m' }, [el('summary', { text: 'More' }), el('div', {}, more)]));
    status(); var w = ed.getAttribute('data-sec'), a = ed.getAttribute('data-add'); sections(); if (D.sections.length) open(find(w) ? w : D.sections[0].key, true); if (w) tab('f'); show(true);
    if (a) { now = D.sections.length ? D.sections[D.sections.length - 1].key : ''; if (D.types[a]) add(a); else { if (D.sections.length) now = D.sections[0].key; kinds(); } history.replaceState(null, '', './?go=edit&p=' + slug); }
  }).catch(function (e) { say(e.message || 'The page could not be opened. Reload to try again.', true); });
})();
