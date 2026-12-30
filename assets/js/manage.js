/* Event Banner Manager and Sermon Manager: picture previews, drag and drop order, YouTube look-up. The forms work without it. */
(function () {
  var d = document, all = function (s, r) { return [].slice.call((r || d).querySelectorAll(s)); };
  /* chosen pictures show at once; very large ones are made smaller before they travel */
  all('[data-pic]').forEach(function (box) {
    var inp = box.querySelector('input[type=file]'), shot = box.querySelector('.shot'), msg = box.querySelector('.msg'), first = shot.innerHTML, self = false;
    inp.addEventListener('change', function () {
      if (self) { self = false; return; }
      var f = inp.files[0]; msg.className = 'msg'; msg.textContent = ''; if (!f) { shot.innerHTML = first; return; }
      if (!/^image\/(jpeg|png|webp)$/.test(f.type)) { msg.className = 'msg bad'; msg.textContent = 'Only JPG, PNG or WebP pictures can be used.'; inp.value = ''; shot.innerHTML = first; return; }
      var u = URL.createObjectURL(f), im = new Image();
      im.onerror = function () { msg.className = 'msg bad'; msg.textContent = 'That picture could not be read.'; inp.value = ''; shot.innerHTML = first; };
      im.onload = function () {
        shot.innerHTML = ''; im.alt = 'New picture'; shot.appendChild(im); spot(); msg.textContent = 'New picture, ' + im.naturalWidth + ' by ' + im.naturalHeight + '. It is saved when you save.';
        if (f.size > 1500000 || im.naturalWidth > 2400) {
          var k = Math.min(1, 2000 / im.naturalWidth), c = d.createElement('canvas'); c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
          c.toBlob(function (b) { if (!b || b.size >= f.size) return; var t = new DataTransfer(); t.items.add(new File([b], 'picture.webp', { type: 'image/webp' })); self = true; inp.files = t.files; setTimeout(function () { self = false; }, 0); }, 'image/webp', .92);
        }
      };
      im.src = u;
    });
  });
  /* the spot to keep in view */
  var fx = d.querySelector('[name=fx]'), fy = d.querySelector('[name=fy]'), desk = d.querySelector('[data-pic=desktop] .shot');
  function spot() {
    if (!desk) return; var i = desk.querySelector('img'), s = desk.querySelector('.spot'); if (!i) return;
    if (!s) { s = d.createElement('span'); s.className = 'spot'; desk.appendChild(s); }
    s.style.left = i.offsetLeft + i.offsetWidth * fx.value / 100 + 'px'; s.style.top = i.offsetTop + i.offsetHeight * fy.value / 100 + 'px';
  }
  if (desk) {
    fx.oninput = fy.oninput = spot; addEventListener('resize', spot); var di = desk.querySelector('img'); if (di) { if (di.complete) spot(); else di.onload = spot; }
    desk.addEventListener('click', function (ev) { var i = desk.querySelector('img'); if (!i) return; var r = i.getBoundingClientRect(); fx.value = Math.round((ev.clientX - r.left) / r.width * 100); fy.value = Math.round((ev.clientY - r.top) / r.height * 100); spot(); });
    var from = d.querySelector('[name=show_from]'), pub = d.querySelector('[data-pub]'), word = function () { if (pub) pub.textContent = from.value && new Date(from.value + ':00+03:00') > new Date() ? 'Schedule' : 'Publish'; }; from.addEventListener('input', word); word();
  }
  /* order by dragging the handle */
  var tb = d.querySelector('[data-order] tbody'), held = null;
  if (tb) {
    tb.addEventListener('dragstart', function (ev) { if (!ev.target.closest('.grip')) return; held = ev.target.closest('tr'); ev.dataTransfer.effectAllowed = 'move'; ev.dataTransfer.setData('text/plain', held.getAttribute('data-id')); ev.dataTransfer.setDragImage(held, 20, 20); setTimeout(function () { held.classList.add('drag'); }, 0); });
    tb.addEventListener('dragover', function (ev) { if (!held) return; ev.preventDefault(); var t = ev.target.closest('tr'); all('.over', tb).forEach(function (x) { x.classList.remove('over'); }); if (t && t !== held) t.classList.add('over'); });
    tb.addEventListener('drop', function (ev) {
      if (!held) return; ev.preventDefault(); var t = ev.target.closest('tr'); if (!t || t === held) return;
      var down = held.compareDocumentPosition(t) & 4; tb.insertBefore(held, down ? t.nextSibling : t);
      var f = new FormData(); f.append('csrf', d.body.getAttribute('data-csrf')); f.append('action', 'banner_order'); f.append('js', '1'); all('tr', tb).forEach(function (r) { f.append('ids[]', r.getAttribute('data-id')); });
      fetch(location.pathname + '?manage=banners', { method: 'POST', body: f, credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { if (!j.ok) throw 0; location.reload(); }).catch(function () { alert('The new order was not saved. Reload the page and try again.'); });
    });
    tb.addEventListener('dragend', function () { if (held) held.classList.remove('drag'); held = null; all('.over', tb).forEach(function (x) { x.classList.remove('over'); }); });
  }
  all('.list tbody').forEach(function (b) { if (!b.children.length) { d.querySelector('[data-empty]').hidden = false; b.parentNode.hidden = true; } });
  var q = d.querySelector('[data-find]'); if (q) q.oninput = function () { var t = q.value.trim().toLowerCase(), n = 0; all('[data-find-in]').forEach(function (r) { var ok = r.getAttribute('data-find-in').indexOf(t) > -1; r.hidden = !ok; r.style.display = ok ? '' : 'none'; if (ok) n++; }); d.querySelector('[data-empty]').hidden = n > 0; };
  /* sermon: the link gives the picture, the player and, when YouTube answers, the title */
  var yt = d.querySelector('[data-sermon] [name=yt]');
  if (yt) {
    var shot = d.querySelector('[data-yt-shot]'), play = d.querySelector('[data-yt-play]'), say = d.querySelector('[data-yt-say]'), title = d.querySelector('[name=title]'), auto = '', last = shot.getAttribute('data-id');
    var read = function () { var m = /^https?:\/\/(?:www\.|m\.|music\.)?(?:youtube(?:-nocookie)?\.com\/(?:watch\?(?:[^#\s]*&)?v=|embed\/|shorts\/|live\/)|youtu\.be\/)([\w-]{11})(?![\w-])/.exec(yt.value.trim()) || /^([\w-]{11})$/.exec(yt.value.trim()); return m ? m[1] : ''; };
    yt.addEventListener('input', function () {
      var id = read(); if (id && id === last) return; last = id; play.hidden = !id; say.className = 'msg' + (id || !yt.value ? '' : ' bad'); say.textContent = id || !yt.value ? '' : 'That is not a YouTube video link yet.';
      shot.innerHTML = id ? '<img src="https://i.ytimg.com/vi/' + id + '/mqdefault.jpg" alt="YouTube picture">' : '<span>Paste a link to see the video</span>'; if (!id) return;
      say.textContent = 'Video found.'; fetch(location.pathname + '?manage=sermons&about=' + id, { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) { if (id !== last || !j.title) return; say.textContent = 'Video found on the channel ' + j.channel + '.'; if (!title.value || title.value === auto) title.value = auto = j.title.slice(0, 160); }).catch(function () {});
    });
    play.onclick = function () { shot.innerHTML = '<iframe title="Video" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin" src="https://www.youtube-nocookie.com/embed/' + read() + '?autoplay=1&rel=0"></iframe>'; };
  }
  /* previews are the real page at its real width, scaled to fit */
  function fit() { all('.fr').forEach(function (f) { var w = +f.getAttribute('data-w'), k = Math.min(1, f.clientWidth / w); f.firstElementChild.style.transform = 'scale(' + k + ')'; f.style.height = f.getAttribute('data-h') * k + 'px'; }); }
  if (d.querySelector('.fr')) { fit(); addEventListener('resize', fit); }
})();

/* Home Churches: press the map to place a zone; see the photograph as the circle it will be */
(function () {
  var W = 35.985, E = 36.185, S = -.36, N = -.235, m = document.querySelector('[data-place]'), f = document.querySelector('[data-focus]');
  if (m) {
    var la = document.querySelector('[name=lat]'), ln = document.querySelector('[name=lng]'), i = m.querySelector('i');
    var put = function () { var a = parseFloat(la.value), o = parseFloat(ln.value), ok = a <= N && a >= S && o >= W && o <= E; i.hidden = !ok; if (ok) { i.style.left = (o - W) / (E - W) * 100 + '%'; i.style.top = (N - a) / (N - S) * 100 + '%'; } };
    m.addEventListener('click', function (e) { var r = m.getBoundingClientRect(); ln.value = (W + (e.clientX - r.left) / r.width * (E - W)).toFixed(5); la.value = (N - (e.clientY - r.top) / r.height * (N - S)).toFixed(5); put(); }); la.addEventListener('input', put); ln.addEventListener('input', put); put();
  }
  if (f) { var go = function () { var g = f.querySelector('.ph-s img'); if (g) g.style.objectPosition = f.querySelector('[name=px]').value + '% ' + f.querySelector('[name=py]').value + '%'; }; f.addEventListener('input', go); new MutationObserver(go).observe(f.querySelector('.ph-s'), { childList: true, subtree: true, attributes: true, attributeFilter: ['src'] }); go(); }
})();
