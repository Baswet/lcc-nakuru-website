/* Management Centre: menu, the picture library, uploads, and the small list tools. Plain forms keep working without it. */
(function () {
  var d = document, csrf = d.body.getAttribute('data-csrf'), all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); }, MC = window.MC = { csrf: csrf };
  MC.post = function (api, o) { var f = new FormData(); f.append('csrf', csrf); Object.keys(o || {}).forEach(function (k) { f.append(k, o[k]); }); return fetch('./?api=' + api, { method: 'POST', body: f, credentials: 'same-origin' }).then(function (r) { return r.json().then(function (j) { if (!r.ok) { var e = new Error(j.error || 'That did not work.'); e.code = r.status; throw e; } return j; }, function () { throw new Error('The server did not answer properly. Try again.'); }); }, function () { throw new Error('No connection. Your work is still on this screen.'); }); };
  var m = d.querySelector('.menu'), nav = d.getElementById('nav'); if (m) m.onclick = function () { var on = nav.classList.toggle('on'); m.setAttribute('aria-expanded', on); };
  d.addEventListener('click', function (e) { all('.who[open],.ed-m[open]').forEach(function (x) { if (!x.contains(e.target)) x.open = false; }); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape') all('.who[open],.ed-m[open]').forEach(function (x) { x.open = false; x.querySelector('summary').focus(); }); });

  /* one file at a time; a photograph over 7.5 MB is made smaller before it travels */
  var small = function (f) { return new Promise(function (ok) { if (!/^image\/(jpeg|png|webp)$/.test(f.type) || f.size < 7500000) return ok(f); var i = new Image(); i.onerror = function () { ok(f); }; i.onload = function () { var k = Math.min(1, 3200 / Math.max(i.naturalWidth, i.naturalHeight)), c = d.createElement('canvas'); c.width = i.naturalWidth * k; c.height = i.naturalHeight * k; c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); c.toBlob(function (b) { ok(b ? new File([b], f.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' }) : f); }, 'image/jpeg', .9); }; i.src = URL.createObjectURL(f); }); };
  MC.upload = function (file, cat, tell) { return small(file).then(function (f) { return new Promise(function (ok, no) { var x = new XMLHttpRequest(), b = new FormData(); b.append('csrf', csrf); b.append('cat', cat || 'Other'); b.append('file', f); x.open('POST', './?api=upload'); x.upload.onprogress = function (e) { if (tell && e.lengthComputable) tell(e.loaded / e.total); }; x.onerror = function () { no(new Error('The connection was lost.')); }; x.onload = function () { var j = {}; try { j = JSON.parse(x.responseText); } catch (q) { /* told below */ } if (j.ok) ok(j); else no(new Error(j.error || 'The file could not be saved.')); }; x.send(b); }); }); };

  /* library */
  var lib = d.getElementById('lib'), done = null, state = { q: '', cat: '' };
  var load = function () { var b = lib.querySelector('.lib-b'); return fetch('./?api=library&q=' + encodeURIComponent(state.q) + '&cat=' + encodeURIComponent(state.cat) + '&n=' + (state.n || 1), { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) { b.innerHTML = h; }).catch(function () { b.innerHTML = '<p>The library could not be opened. You may not have access to it, or you have been signed out.</p>'; }); };
  MC.pick = function (cb) { done = cb; if (!lib.open) lib.showModal(); if (!lib.querySelector('.wall')) load(); };
  if (lib) {
    lib.addEventListener('click', function (e) { var b = e.target.closest('[data-path]'), c = e.target.closest('[data-cat]'); if (b) { lib.close(); if (done) done({ src: b.getAttribute('data-path'), alt: b.getAttribute('data-alt') || '' }); } else if (c) { state.cat = c.getAttribute('data-cat'); load(); } else if (e.target.closest('[data-close]') || e.target === lib) lib.close(); });
    var wait; lib.addEventListener('input', function (e) { if (e.target.type !== 'search') return; state.q = e.target.value; clearTimeout(wait); wait = setTimeout(function () { load().then(function () { var i = lib.querySelector('[type=search]'); if (i) { i.focus(); i.setSelectionRange(i.value.length, i.value.length); } }); }, 350); });
    lib.addEventListener('change', function (e) { if (e.target.type !== 'file' || !e.target.files[0]) return; var say = lib.querySelector('.lib-m'); say.textContent = 'Uploading…'; MC.upload(e.target.files[0], state.cat, function (p) { say.textContent = 'Uploading, ' + Math.round(p * 100) + '%'; }).then(function (j) { if (!/webp$/.test(j.path)) { say.textContent = 'Saved in the library, but it is not a picture.'; return; } lib.querySelector('.lib-b').innerHTML = ''; lib.close(); if (done) done({ src: j.path, alt: '' }); }, function (x) { say.textContent = x.message; }); });
  }
  d.addEventListener('click', function (e) {
    var p = e.target.closest('[data-photo]'); if (p && e.target.closest('[data-choose]')) MC.pick(function (r) { p.querySelector('input').value = r.src; p.querySelector('.ph-s').innerHTML = '<img alt="">'; p.querySelector('img').src = '../' + r.src; p.querySelector('[data-clear]').hidden = false; var a = p.parentNode.querySelector('[name=alt]'); if (a && !a.value) a.value = r.alt; dirty = true; });
    if (p && e.target.closest('[data-clear]')) { p.querySelector('input').value = ''; p.querySelector('.ph-s').innerHTML = '<span>No picture chosen</span>'; e.target.hidden = true; }
    var c = e.target.closest('[data-copy]'); if (c) { var i = c.parentNode.querySelector('input'); i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).then(function () { c.textContent = 'Copied'; }, function () { d.execCommand('copy'); c.textContent = 'Copied'; }); }
    /* order and extra questions */
    var li = e.target.closest('.qs li'); if (li) { if (e.target.closest('[data-up]') && li.previousElementSibling) { li.parentNode.insertBefore(li, li.previousElementSibling); e.target.focus(); } if (e.target.closest('[data-down]') && li.nextElementSibling) { li.parentNode.insertBefore(li.nextElementSibling, li); e.target.focus(); } if (e.target.closest('[data-remove]')) li.remove(); }
    if (e.target.closest('[data-add]') && d.querySelector('[data-more]')) { var L = d.querySelector('[data-more]'), b = L.querySelector('[data-blank]'), n = b.cloneNode(true); n.hidden = false; n.removeAttribute('data-blank'); L.insertBefore(n, b); n.querySelector('input:not([type=hidden])').focus(); }
  });

  /* dropping photographs on the library page */
  var box = d.querySelector('[data-upload]');
  if (box) {
    var ups = box.querySelector('.ups'), queue = [], busy = false, any = false, step = function () {
      if (busy) return; var x = queue.shift(); if (!x) { if (any && !ups.querySelector('.no')) location.reload(); return; } busy = true;
      MC.upload(x.f, box.querySelector('select').value, function (p) { x.li.querySelector('progress').value = p; }).then(function () { any = true; x.li.lastChild.textContent = 'Saved'; }, function (e) { x.li.lastChild.textContent = e.message; x.li.lastChild.className = 'no'; }).then(function () { busy = false; step(); });
    }, take = function (fs) { [].forEach.call(fs, function (f) { var li = d.createElement('li'); li.innerHTML = '<span></span><span><progress max="1" value="0"></progress></span>'; li.firstChild.textContent = f.name; ups.appendChild(li); queue.push({ f: f, li: li }); }); step(); };
    box.querySelector('[type=file]').onchange = function () { take(this.files); this.value = ''; };
    ['dragover', 'dragleave', 'drop'].forEach(function (t) { box.addEventListener(t, function (e) { e.preventDefault(); box.classList.toggle('on', t === 'dragover'); if (t === 'drop') take(e.dataTransfer.files); }); });
  }
  /* ministries only matter for people who look after some */
  var as = d.querySelector('[data-assign]'), role = d.querySelector('[name=role]'); if (as && role) { var sh = function () { as.hidden = role.value === 'super' || role.value === 'editor'; }; role.addEventListener('change', sh); sh(); }
  /* leaving with something unsaved */
  var dirty = false; d.addEventListener('input', function (e) { var f = e.target.closest('form[method=post]'); if (f && f.closest('main') && !f.closest('.door')) dirty = true; }); d.addEventListener('submit', function () { dirty = false; }); addEventListener('beforeunload', function (e) { if (dirty || (MC.busy && MC.busy())) e.preventDefault(); });
})();
