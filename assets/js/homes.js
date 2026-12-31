/* Home Churches: Earth, Africa, Kenya, Nakuru, then the zones. One MapLibre canvas makes the whole journey.
   Without WebGL, on a very slow line, or with reduced motion, a drawn map with the same zones takes its place.
   The visitor's position is used only on this device; it is never sent or kept. */
(function () {
  var d = document, S = d.querySelector('.hm-stage'); if (!S) return;
  var $ = function (q, c) { return (c || d).querySelector(q); }, all = function (q, c) { return [].slice.call((c || d).querySelectorAll(q)); };
  var Z = []; try { Z = JSON.parse($('#hm-data').textContent); } catch (e) { /* the written list still works */ }
  var P = Z.filter(function (z) { return z.at; }), by = {}; Z.forEach(function (z) { by[z.id] = z; });
  var still = matchMedia('(prefers-reduced-motion:reduce)').matches, small = matchMedia('(max-width:760px)');
  var box = $('[data-map]'), fly = $('[data-fly]'), panel = $('[data-panel]'), find = $('[data-find]'), card = $('[data-zone-panel]'), ctl = $('[data-ctl]'), tell = $('[data-tell]'), list = $('[data-list]'), grip = $('[data-grip]');
  var M, map, mode = '', run = 0, sel = '', pins = {}, here = null, near = [], arrived = false, started = false, ready = false;
  var B = [[Infinity, Infinity], [-Infinity, -Infinity]];
  P.forEach(function (z) { B = [[Math.min(B[0][0], z.at[1]), Math.min(B[0][1], z.at[0])], [Math.max(B[1][0], z.at[1]), Math.max(B[1][1], z.at[0])]]; });
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };

  /* ---------- the room the panel leaves for the map */
  function room() {
    var w = S.clientWidth, h = S.clientHeight;
    if (!small.matches) return { left: panel.offsetLeft + panel.offsetWidth, right: 0, top: 0, bottom: 0, w: w, h: h };
    return { left: 0, right: 0, top: 0, bottom: !arrived ? h * .3 : sel ? Math.min(h * .66, 540) : panel.classList.contains('is-low') ? 292 : Math.min(h * .76, 600), w: w, h: h };
  }
  function tight() { return S.clientWidth - (small.matches ? 0 : panel.offsetWidth) < 600; }
  function pad(extra) { var r = room(), x = extra || 0; return { left: r.left + x, right: r.right + x + (small.matches ? 0 : arrived ? 74 : 24), top: r.top + x + (small.matches && arrived ? 34 : 0), bottom: r.bottom + x }; }
  /* the zoom at which the whole Earth has the width we want */
  function earthZoom() { var r = room(), D = Math.min(r.w - r.left, r.h - r.bottom) * (small.matches ? .9 : .8), c = 1.5 * r.h, s = Math.sin(Math.atan(D / 2 / c)), R = s * c / (1 - s); return Math.log(2 * Math.PI * R / 512) / Math.LN2; }

  /* ---------- pins, in either map */
  function pin(z) {
    var b = d.createElement('button'); b.type = 'button'; b.className = 'hm-pin'; b.setAttribute('data-zone', z.id); b.setAttribute('aria-label', 'Zone ' + z.n + ', ' + z.name);
    b.innerHTML = '<b>' + z.n + '</b><span>' + esc(z.name) + '</span>'; b.style.setProperty('--i', z.n);
    b.addEventListener('click', function (e) { e.stopPropagation(); var g = b.getAttribute('data-group'); if (g) { spread(g.split(',')); } else open(z.id); }); return b;
  }
  /* Pins that would sit on top of each other wait inside one, which opens when pressed. Names show where there is room. */
  function tidy() {
    if (!arrived || !P.length) return; var signed = edges(), pts = P.map(function (z) { var q = place(z.at); return { z: z, x: q.x, y: q.y, el: pins[z.id] }; }), gap = small.matches ? 35 : 39, used = [], boxes = signed;
    pts.sort(function (a, b) { return (b.z.id === sel) - (a.z.id === sel) || (near.indexOf(a.z.id) < 0) - (near.indexOf(b.z.id) < 0) || a.z.n - b.z.n; });
    pts.forEach(function (p) {
      var g = used.filter(function (u) { return Math.hypot(u.x - p.x, u.y - p.y) < gap; })[0];
      if (g) { g.in.push(p.z.id); p.el.classList.add('is-in'); p.el.tabIndex = -1; } else { p.in = [p.z.id]; used.push(p); p.el.classList.remove('is-in'); p.el.tabIndex = 0; }
    });
    used.forEach(function (p) {
      var n = p.in.length, b = p.el; boxes.push([p.x - 20, p.y - 20, p.x + 20, p.y + 20]); b.classList.toggle('is-group', n > 1 && p.z.id !== sel);
      if (n > 1 && p.z.id !== sel) { b.setAttribute('data-group', p.in.join(',')); b.firstChild.textContent = p.in.map(function (i) { return by[i].n; }).sort(function (a, c) { return a - c; }).join(' · '); b.setAttribute('aria-label', n + ' zones close together: ' + p.in.map(function (i) { return by[i].name; }).join(', ') + '. Move closer'); }
      else { b.removeAttribute('data-group'); b.firstChild.textContent = p.z.n; b.setAttribute('aria-label', 'Zone ' + p.z.n + ', ' + p.z.name); }
    });
    used.forEach(function (p) {
      var w = p.z.name.length * 7.6 + 12, r = [p.x + 21, p.y - 11, p.x + 21 + w, p.y + 11], l = [p.x - 21 - w, p.y - 11, p.x - 21, p.y + 11], t = [p.x - w / 2, p.y - 42, p.x + w / 2, p.y - 20], b = [p.x - w / 2, p.y + 20, p.x + w / 2, p.y + 42], R = room();
      var free = function (q) { return q[2] < R.w - 8 && q[0] > R.left + 4 && !boxes.some(function (o) { return o[0] < q[2] && o[2] > q[0] && o[1] < q[3] && o[3] > q[1]; }); };
      var side = p.el.hasAttribute('data-group') ? '' : free(r) ? 'r' : free(l) ? 'l' : free(t) ? 't' : free(b) ? 'b' : ''; if (side) boxes.push({ r: r, l: l, t: t, b: b }[side]); p.el.setAttribute('data-side', side || (p.z.id === sel ? 'r' : ''));
    });
  }
  /* on a phone the map opens on the town; a zone beyond the edge waits there as a small sign */
  var signs = {}; function edges() { var o = [];
    P.forEach(function (z) {
      var b = signs[z.id], r = room(), q = place(z.at), show = tight() && arrived && !sel && !near.length && S.getAttribute('data-view') !== 'list' && (q.x < r.left + 4 || q.x > r.w - 4 || q.y < 4 || q.y > r.h - r.bottom - 4); if (!show) { if (b) b.hidden = true; return; }
      if (!b) { b = signs[z.id] = d.createElement('button'); b.type = 'button'; b.className = 'hm-sign'; b.innerHTML = '<b>' + z.n + '</b>' + esc(z.name); b.setAttribute('data-zone', z.id); S.appendChild(b); }
      b.hidden = false; var w = b.offsetWidth, x = Math.max(r.left + 8, Math.min(r.w - w - (small.matches ? 8 : 74), q.x - w / 2)), y = Math.max(small.matches ? 50 : 24, Math.min(r.h - r.bottom - (small.matches ? 46 : 60), q.y)); if (small.matches && x > r.w - w - 70 && y < 128) y = 128; b.style.transform = 'translate(' + x + 'px,' + y + 'px)'; o.push([x - 4, y - 20, x + w + 4, y + 20]);
    }); return o;
  }
  function town0() { var c = P.filter(function (z) { return z.at[1] > 36.035 && z.at[1] < 36.095; }), b = [[Infinity, Infinity], [-Infinity, -Infinity]]; (c.length > 4 ? c : P).forEach(function (z) { b = [[Math.min(b[0][0], z.at[1]), Math.min(b[0][1], z.at[0])], [Math.max(b[1][0], z.at[1]), Math.max(b[1][1], z.at[0])]]; }); return b; }
  function spread(ids) {
    var b = [[Infinity, Infinity], [-Infinity, -Infinity]]; ids.forEach(function (i) { var a = by[i].at; b = [[Math.min(b[0][0], a[1]), Math.min(b[0][1], a[0])], [Math.max(b[1][0], a[1]), Math.max(b[1][1], a[0])]]; });
    if (mode === 'gl') frame(b, small.matches ? 54 : 130, 15, still ? 0 : 900); else flatTo([(b[0][1] + b[1][1]) / 2, (b[0][0] + b[1][0]) / 2], 3.4);
  }

  /* ---------- the drawn map */
  var FB = { w: 35.985, e: 36.185, s: -.36, n: -.235, W: 2000, H: 1249 }, F = { x: 0, y: 0, k: 1 }, flat;
  function flatPt(a) { return { x: (a[1] - FB.w) / (FB.e - FB.w) * FB.W, y: (FB.n - a[0]) / (FB.n - FB.s) * FB.H }; }
  function flatFit() { var r = room(), a = flatPt([B[1][1], B[0][0]]), b = flatPt([B[0][1], B[1][0]]), m = small.matches ? 34 : 84; return Math.min((r.w - r.left - 2 * m) / (b.x - a.x), (r.h - r.bottom - 2 * m) / (b.y - a.y)); }
  function flatDraw() {
    var r = room(), k = F.k, minx = r.w - FB.W * k, miny = r.h - FB.H * k; F.x = Math.min(r.left, Math.max(minx, F.x)); F.y = Math.min(0, Math.max(miny - r.bottom, F.y));
    flat.style.transform = 'translate(' + F.x + 'px,' + F.y + 'px) scale(' + k + ')'; P.forEach(function (z) { var q = place(z.at); pins[z.id].style.transform = 'translate(' + q.x + 'px,' + q.y + 'px)'; }); tidy();
  }
  function flatTo(at, times) { var r = room(), q = flatPt(at); F.k = Math.min(2.4, flatFit() * times); F.x = r.left + (r.w - r.left) / 2 - q.x * F.k; F.y = (r.h - r.bottom) / 2 - q.y * F.k; flatDraw(); }
  function flatAll() { flatTo([(B[0][1] + B[1][1]) / 2, (B[0][0] + B[1][0]) / 2], 1); }
  function useFlat() {
    if (mode === 'flat') return; mode = 'flat'; S.setAttribute('data-mode', 'flat'); if (map) { try { map.remove(); } catch (e) { /* already gone */ } map = null; } box.textContent = '';
    flat = new Image(); flat.src = 'assets/map/nakuru.webp'; flat.alt = 'Map of Nakuru'; flat.className = 'hm-flat'; flat.draggable = false; box.appendChild(flat); pins = {}; P.forEach(function (z) { box.appendChild(pins[z.id] = pin(z)); });
    var p0 = null; box.addEventListener('pointerdown', function (e) { if (e.target.closest('button')) return; p0 = [e.clientX - F.x, e.clientY - F.y]; box.setPointerCapture(e.pointerId); });
    box.addEventListener('pointermove', function (e) { if (p0) { F.x = e.clientX - p0[0]; F.y = e.clientY - p0[1]; flatDraw(); } }); ['pointerup', 'pointercancel'].forEach(function (t) { box.addEventListener(t, function () { p0 = null; }); });
    run++; arrive(true);
  }
  function place(a) { if (mode === 'gl') return map.project([a[1], a[0]]); var q = flatPt(a); return { x: q.x * F.k + F.x, y: q.y * F.k + F.y }; }

  /* ---------- Earth */
  var LAND = '#F3F1E9';
  function style() {
    var u = new URL('assets/map/', d.baseURI).href, near = ['interpolate', ['linear'], ['zoom'], 9.2, 0, 10.6, 1];
    var src = { n: { type: 'geojson', data: u + 'nakuru.json' }, a: { type: 'geojson', data: u + 'africa.json' }, s: { type: 'geojson', data: soft() }, h: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } } };
    var L = [{ id: 'bg', type: 'background', paint: { 'background-color': ['interpolate', ['linear'], ['zoom'], 8.8, '#0B2A5C', 10.4, LAND] } }];
    var T = { 3: null, 4: [-30, -40, 65, 42], 5: [10, -20, 55, 20], 6: [26, -9, 47, 9], 7: [31, -5, 41, 5], 8: [33.5, -2.5, 38.5, 2] };
    Object.keys(T).forEach(function (z) { var o = { type: 'raster', tiles: [u + 'earth/{z}/{x}/{y}.webp'], tileSize: 256, minzoom: z === '3' ? 0 : +z, maxzoom: +z }; if (T[z]) o.bounds = T[z]; src['e' + z] = o; var l = { id: 'e' + z, type: 'raster', source: 'e' + z, maxzoom: 11, paint: { 'raster-opacity': ['interpolate', ['linear'], ['zoom'], 9, 1, 10.5, 0], 'raster-fade-duration': 250, 'raster-saturation': .08, 'raster-brightness-min': .09, 'raster-contrast': .06 } }; if (T[z]) l.minzoom = +z - 1; L.push(l); });
    var k = function (v) { return ['==', ['get', 'k'], v]; }, road = function (c) { return ['all', k('road'), ['==', ['get', 'c'], c]]; };
    var fill = function (id, v, c) { L.push({ id: id, type: 'fill', source: 'n', minzoom: 9, filter: k(v), paint: { 'fill-color': c, 'fill-opacity': near } }); };
    var line = function (id, c, col, w, mz) { L.push({ id: id, type: 'line', source: 'n', minzoom: mz || 9.2, filter: road(c), layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': col, 'line-opacity': near, 'line-width': ['interpolate', ['exponential', 1.5], ['zoom'], 10, w[0], 13, w[1], 16, w[2]] } }); };
    fill('town', 'town', '#EAE6DA'); fill('park', 'park', '#DDE5D3'); fill('green', 'green', '#DDE5D3'); fill('lake', 'lake', '#B9C8EC');
    line('w', 'w', '#B9C8EC', [.4, 1.4, 4]); line('r4', 4, '#FFFFFF', [.2, 1.7, 9], 10.2); line('rail', 'r', '#C9CBD8', [.4, 1.2, 2.5]); line('r3', 3, '#FFFFFF', [.8, 3, 13]); line('r2', 2, '#C4CCEB', [1, 3.6, 14]); line('r1', 1, '#8E9BD6', [1.4, 4.6, 16]);
    L.push({ id: 'af', type: 'line', source: 'a', maxzoom: 7, paint: { 'line-color': '#FFFFFF', 'line-width': .7, 'line-opacity': 0, 'line-opacity-transition': { duration: 900 } } },
      { id: 'ke-f', type: 'fill', source: 'a', maxzoom: 9.5, filter: k('kenya'), paint: { 'fill-color': '#EE283B', 'fill-opacity': 0, 'fill-opacity-transition': { duration: 900 } } },
      { id: 'ke', type: 'line', source: 'a', maxzoom: 9.5, filter: k('kenya'), paint: { 'line-color': '#FFFFFF', 'line-width': 2.4, 'line-opacity': 0, 'line-opacity-transition': { duration: 900 } } },
      { id: 'soft', type: 'fill', source: 's', minzoom: 10, paint: { 'fill-color': '#24338A', 'fill-opacity': 0, 'fill-opacity-transition': { duration: 700 } } },
      { id: 'soft-on', type: 'fill', source: 's', minzoom: 10, filter: k(''), paint: { 'fill-color': '#EE283B', 'fill-opacity': .13 } },
      { id: 'lake-t', type: 'symbol', source: 'n', minzoom: 11, filter: ['==', ['get', 'n'], 'Lake Nakuru'], layout: { 'text-field': 'Lake Nakuru', 'text-font': ['Fraunces'], 'text-size': 17 }, paint: { 'text-color': '#3B4C9E' } },
      { id: 'road-t', type: 'symbol', source: 'n', minzoom: 13, filter: ['all', k('road'), ['has', 'n'], ['!=', ['get', 'c'], 3]], layout: { 'symbol-placement': 'line', 'symbol-spacing': 420, 'text-field': ['get', 'n'], 'text-font': ['Inter Tight'], 'text-size': 12 }, paint: { 'text-color': '#535B75', 'text-halo-color': LAND, 'text-halo-width': 1.6 } },
      { id: 'hood', type: 'circle', source: 'h', minzoom: 11, paint: { 'circle-radius': ['case', ['get', 'on'], 5, 3], 'circle-color': ['case', ['get', 'on'], '#CC1B2D', '#24338A'], 'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5, 'circle-opacity': ['step', ['zoom'], ['case', ['get', 'on'], 1, 0], 13, 1], 'circle-stroke-opacity': ['step', ['zoom'], ['case', ['get', 'on'], 1, 0], 13, 1] } },
      { id: 'hood-t', type: 'symbol', source: 'h', minzoom: 11, layout: { 'text-field': ['step', ['zoom'], ['case', ['get', 'on'], ['get', 'name'], ''], 13, ['get', 'name']], 'text-font': ['Inter Tight'], 'text-size': 14, 'text-variable-anchor': ['top', 'bottom', 'left', 'right'], 'text-radial-offset': ['case', ['get', 'on'], 1.15, .7], 'symbol-sort-key': ['case', ['get', 'on'], 0, 1] }, paint: { 'text-color': ['case', ['get', 'on'], '#A31223', '#18246B'], 'text-halo-color': '#fff', 'text-halo-width': 1.8 } });
    return { version: 8, projection: { type: 'globe' }, sky: { 'atmosphere-blend': ['interpolate', ['linear'], ['zoom'], 0, .55, 5, .35, 7, 0] }, light: { anchor: 'viewport', position: [1.5, 210, 40] }, sources: src, layers: L };
  }
  /* a soft edge around the middle of each zone: an area, not an address */
  function soft() { return { type: 'FeatureCollection', features: P.map(function (z) { var r = [], n = 48; for (var i = 0; i <= n; i++) { var t = i / n * 2 * Math.PI; r.push([z.at[1] + Math.cos(t) * .0052, z.at[0] + Math.sin(t) * .0052]); } return { type: 'Feature', properties: { k: z.id }, geometry: { type: 'Polygon', coordinates: [r] } }; }) }; }
  function hoods() {
    if (mode !== 'gl' || !ready) return; var f = []; Z.forEach(function (z) { z.areas.forEach(function (a) { if (a.at) f.push({ type: 'Feature', properties: { name: a.name, on: z.id === sel }, geometry: { type: 'Point', coordinates: [a.at[1], a.at[0]] } }); }); });
    map.getSource('h').setData({ type: 'FeatureCollection', features: f }); map.setFilter('soft-on', ['==', ['get', 'k'], sel]);
  }
  function webgl() { try { return !!d.createElement('canvas').getContext('webgl2'); } catch (e) { return false; } }
  function load() {
    var c = navigator.connection || {}; if (!P.length || !webgl() || c.saveData || /2g/.test(c.effectiveType || '')) { useFlat(); return; }
    mode = 'gl'; S.setAttribute('data-mode', 'gl'); if (!still) { S.setAttribute('data-at', 'earth'); fly.hidden = false; }
    var slow = setTimeout(function () { if (!ready) useFlat(); }, 20000);
    import(new URL('assets/map/maplibre.js', d.baseURI).href).then(function (m) {
      if (mode !== 'gl') return; M = m.default || m; M.setWorkerUrl(new URL('assets/map/maplibre-worker.js', d.baseURI).href);
      map = new M.Map({ container: box, style: style(), center: [6, 6], zoom: earthZoom(), attributionControl: false, dragRotate: false, pitchWithRotate: false, scrollZoom: false, minZoom: .3, maxZoom: 16.5, fadeDuration: 200, locale: { 'Map.Title': 'Map of LCC Home Church zones in Nakuru' } });
      map.touchZoomRotate.disableRotation(); map.touchPitch.disable(); map.setPadding(pad()); map.jumpTo({ center: [6, 6], zoom: earthZoom() }); window.lccHomes = map;
      map.on('load', function () {
        ready = true; clearTimeout(slow); S.classList.add('is-ready'); ring(); hoods(); P.forEach(function (z) { pins[z.id] = pin(z); new M.Marker({ element: pins[z.id], anchor: 'center', opacityWhenCovered: '0' }).setLngLat([z.at[1], z.at[0]]).addTo(map); });
        turn(); if (still) arrive(true); else if (started) journey();
      });
      var t = 0; map.on('move', function () { if (!t) t = requestAnimationFrame(function () { t = 0; tidy(); }); }); map.on('moveend', tidy);
      ['dragstart', 'touchstart', 'mousedown'].forEach(function (e) { map.on(e, function () { if (!arrived && !run) held = true; }); });
      /* the page keeps the wheel until someone has pressed the map */
      map.on('click', function () { if (arrived) map.scrollZoom.enable(); }); box.addEventListener('pointerleave', function () { if (map) map.scrollZoom.disable(); });
      map.getCanvas().addEventListener('webglcontextlost', function () { useFlat(); });
    }).catch(function () { clearTimeout(slow); useFlat(); });
  }
  var held = false, seen = false;

  /* ---------- scroll held while the globe plays, released once the map and the finder are on screen
     31 Dec 2026 instruction: a visitor must not be able to scroll past the introduction while it runs.
     Cancelling the scroll gesture itself (not hiding overflow) keeps the page exactly where it was,
     keeps the map's own touch/drag working, and a hard timeout below means a stall never traps anyone. */
  var locked = false, lockTimer = 0;
  function lockScroll() { if (locked || still) return; locked = true; S.classList.add('is-locked'); clearTimeout(lockTimer); lockTimer = setTimeout(unlockScroll, 6000); }
  function unlockScroll() { if (!locked) return; locked = false; S.classList.remove('is-locked'); clearTimeout(lockTimer); }
  var scrollKeys = { ArrowDown: 1, ArrowUp: 1, PageDown: 1, PageUp: 1, ' ': 1, Home: 1, End: 1 };
  addEventListener('wheel', function (e) { if (locked) e.preventDefault(); }, { passive: false });
  addEventListener('touchmove', function (e) { if (locked) e.preventDefault(); }, { passive: false });
  addEventListener('keydown', function (e) {
    if (!locked || !scrollKeys[e.key]) return; var t = e.target, tag = (t && t.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || tag === 'button' || tag === 'a' || (t && t.isContentEditable)) return; e.preventDefault();
  }, { passive: false });
  /* a slow turn, only while the globe is on screen and nobody is holding it */
  function turn() { var last = performance.now(); (function step(t) { if (run || arrived || mode !== 'gl') return; if (seen && !held && !d.hidden && !still) { var c = map.getCenter(); map.jumpTo({ center: [c.lng + Math.min(60, t - last) * .004, c.lat] }); } last = t; requestAnimationFrame(step); })(last); }

  /* the view that holds these places in the room beside the panel */
  function cam(b, x, top) {
    var r = room(), my = function (l) { return .5 - Math.log(Math.tan(Math.PI / 4 + l * Math.PI / 360)) / (2 * Math.PI); }, dx = Math.max(1e-7, (b[1][0] - b[0][0]) / 360), dy = Math.max(1e-7, my(b[0][1]) - my(b[1][1])), y = (my(b[0][1]) + my(b[1][1])) / 2;
    var q = pad(), W = r.w - q.left - q.right - 2 * x, H = r.h - q.top - q.bottom - 2 * x; return { center: [(b[0][0] + b[1][0]) / 2, Math.atan(Math.sinh(Math.PI * (1 - 2 * y))) * 180 / Math.PI], zoom: Math.min(top, Math.log(Math.min(Math.max(60, W) / dx, Math.max(60, H) / dy) / 512) / Math.LN2) };
  }
  function frame(b, x, top, ms) { var c = cam(b, x, top); c.padding = pad(); c.duration = ms; c.essential = true; if (ms) map.easeTo(c); else map.jumpTo(c); }

  /* ---------- the journey */
  var STOPS = ['earth', 'africa', 'kenya', 'nakuru', 'map'], SAY = { earth: ['Earth', 'One church.'], africa: ['Africa', 'Many communities.'], kenya: ['Kenya', 'One family.'], nakuru: ['Nakuru', 'And a place close to you.'] };
  function at(s) { S.setAttribute('data-at', s); if (SAY[s]) { $('[data-where]').textContent = SAY[s][0]; $('[data-what]').textContent = SAY[s][1]; } var i = STOPS.indexOf(s); all('.hm-steps li').forEach(function (l, j) { l.classList.toggle('on', j <= i); }); }
  function go(o, ms) { return new Promise(function (r) { var done = function () { r(); }; map.once('moveend', done); setTimeout(done, ms + 700); o.duration = ms; o.essential = true; o.padding = pad(); o.easing = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }; map.easeTo(o); }); }
  function paint(l, p, v) { if (map && map.getLayer(l)) map.setPaintProperty(l, p, v); }
  function journey() {
    if (mode !== 'gl' || !ready || arrived || run) return; var me = ++run, ok = function () { return me === run && mode === 'gl'; }, r = room(), e = earthZoom(), fit = function (b, x) { return cam(b, x, 9); };
    lockScroll(); S.classList.add('is-going'); var k = fit([[33.9, -4.7], [41.9, 5]], small.matches ? 16 : 60);
    /* extremely fast, 31 Dec 2026 instruction: the whole reveal in about three seconds, scroll held until the location finder is on screen */
    go({ center: [18, 3], zoom: e + .55 }, 700).then(function () { if (!ok()) return; at('africa'); paint('af', 'line-opacity', .55); return wait(260); })
      .then(function () { if (!ok()) return; return go({ center: k.center, zoom: k.zoom }, 850); })
      .then(function () { if (!ok()) return; at('kenya'); paint('af', 'line-opacity', .25); paint('ke', 'line-opacity', .95); paint('ke-f', 'fill-opacity', .22); return wait(300); })
      .then(function () { if (!ok()) return; paint('ke-f', 'fill-opacity', 0); return go({ center: [36.12, -.36], zoom: small.matches ? 8 : 8.7 }, 900); })
      .then(function () { if (!ok()) return; at('nakuru'); spot(true); return wait(350); })
      .then(function () { if (ok()) arrive(false); });
  }
  var town = null; function spot(on) { if (!on) { if (town) town.remove(); return; } if (!town) { var i = d.createElement('i'); i.className = 'hm-spot'; town = new M.Marker({ element: i }); } town.setLngLat([36.07, -.29]).addTo(map); }
  function whole(ms) { if (mode === 'flat') { flatAll(); return; } if (!map) return; frame(B, small.matches ? 30 : 44, 13.5, still ? 0 : ms == null ? 650 : ms); }
  function arrive(now) {
    unlockScroll(); run++; arrived = true; S.classList.remove('is-going'); at('map'); fly.hidden = true; ctl.hidden = false; $('[data-again]').hidden = mode !== 'gl' || still; panel.classList.toggle('is-low', small.matches);
    if (mode === 'gl') { spot(false); paint('ke', 'line-opacity', 0); paint('ke-f', 'fill-opacity', 0); paint('af', 'line-opacity', 0); paint('soft', 'fill-opacity', ['interpolate', ['linear'], ['zoom'], 12, .07, 13.2, 0]); map.stop(); map.setMinZoom(.3); if (tight()) frame(town0(), small.matches ? 26 : 34, 13.5, now || still ? 0 : 650); else whole(now ? 0 : 650); map.once('moveend', function () { if (arrived) { map.setMaxBounds([[35.6, -.62], [36.5, .02]]); } tidy(); }); }
    else requestAnimationFrame(function () { if (tight()) { var b = town0(); flatTo([(b[0][1] + b[1][1]) / 2, (b[0][0] + b[1][0]) / 2], 2.1); } else flatAll(); });
    S.classList.add('is-here'); ring(); hoods(); if (pend) { var p = pend; pend = ''; p === 'near' ? locate() : open(p); }
  }
  function again() { if (mode !== 'gl') return; close(true); map.setMaxBounds(null); arrived = false; run = 0; held = false; S.classList.remove('is-here'); paint('soft', 'fill-opacity', 0); view('map'); ctl.hidden = true; fly.hidden = false; at('earth'); map.setPadding(pad()); map.jumpTo({ center: [6, 6], zoom: earthZoom() }); setTimeout(function () { journey(); }, 900); }
  var pend = '';

  /* ---------- the panel */
  function view(v) { S.setAttribute('data-view', v); all('[data-view]', find).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view') === v)); }); if (v === 'list') low(false); else if (small.matches) low(true); }
  function low(x) { panel.classList.toggle('is-low', x && small.matches); grip.setAttribute('aria-expanded', String(!x)); }
  function mark() {
    P.forEach(function (z) { var b = pins[z.id]; if (!b) return; b.classList.toggle('is-on', z.id === sel); b.classList.toggle('is-near', near.indexOf(z.id) >= 0); if (z.id === sel) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    all('.hm-z', list).forEach(function (l) { l.classList.toggle('is-near', near.indexOf(l.id.slice(5)) >= 0); });
  }
  /* the marker and its neighbourhoods, held in the room the panel leaves */
  function hold(z, ms) { var p = [z.at].concat(z.areas.filter(function (a) { return a.at && Math.hypot(a.at[0] - z.at[0], a.at[1] - z.at[1]) < .03; }).map(function (a) { return a.at; }));
      if (mode === 'gl') { var b = [[Infinity, Infinity], [-Infinity, -Infinity]]; p.forEach(function (a) { b = [[Math.min(b[0][0], a[1]), Math.min(b[0][1], a[0])], [Math.max(b[1][0], a[1]), Math.max(b[1][1], a[0])]]; }); frame(b, small.matches ? 44 : 120, 14.2, ms); } else flatTo(z.at, 2.2); }
  function open(id, quiet) {
    var z = by[id]; if (!z) return; if (!arrived) { pend = id; if (ready || mode === 'flat') arrive(true); else started = true; return; } sel = id; if (S.getAttribute('data-view') === 'list') view('map');
    var i = Z.indexOf(z), pr = Z[(i + Z.length - 1) % Z.length], nx = Z[(i + 1) % Z.length], km = here && here.good && z.at ? dist(here, z) : null;
    card.innerHTML = '<div class="hm-bar"><button type="button" class="hm-back" data-back>All zones</button><span><button type="button" data-zone="' + pr.id + '" aria-label="Previous zone, ' + esc(pr.name) + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-zone="' + nx.id + '" aria-label="Next zone, ' + esc(nx.name) + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></span></div>' +
      '<div class="hm-in"><figure>' + z.pic + '</figure><div class="hm-ti"><p>Zone ' + z.n + (km != null ? ', ' + say(km) + ' from you' : '') + '</p><h2 id="hm-zn" tabindex="-1">' + esc(z.name) + '</h2></div>' +
      '<div class="hm-tx"><p class="hm-li">' + esc(z.line) + '</p>' + (z.areas.length ? '<h3>Neighbourhoods</h3><ul>' + z.areas.map(function (a) { return '<li>' + esc(a.name) + '</li>'; }).join('') + '</ul>' : '') +
      (z.when || z.place ? '<h3>Where and when</h3><p>' + esc([z.when, z.place].filter(Boolean).join(', ')) + '</p>' : '') + '</div>' +
      '<button type="button" class="btn hm-red" data-join="' + z.id + '">Join This Home Church</button><p class="hm-sm">' + (z.at ? 'The marker shows the area. ' : '') + 'The LCC team will tell you where and when to meet.</p></div>';
    find.hidden = true; card.hidden = false; card.scrollTop = 0; S.classList.add('has-zone'); panel.classList.remove('is-low'); mark(); hoods();
    if (!quiet) $('#hm-zn').focus({ preventScroll: true }); try { history.replaceState(null, '', '#zone-' + id); } catch (e) { /* fine */ }
    if (z.at) setTimeout(function () { if (sel === id) hold(z, still ? 0 : 1100); }, 30);
  }
  function close(quiet) { if (!sel) return; var was = sel; sel = ''; card.hidden = true; find.hidden = false; S.classList.remove('has-zone'); if (small.matches) low(true); mark(); hoods(); try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { /* fine */ } if (!quiet) { whole(); var a = $('#zone-' + was + ' a', list); if (a) a.focus({ preventScroll: !0 }); } }

  /* ---------- search: forgiving about spelling */
  var fold = function (s) { return s.toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, '').replace(/ph/g, 'f').replace(/(.)\1+/g, '$1').trim(); };
  function off(a, b) { var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j; for (i = 1; i <= a.length; i++) { var l = p[0]; p[0] = i; for (j = 1; j <= b.length; j++) { var t = p[j]; p[j] = Math.min(p[j] + 1, p[j - 1] + 1, l + (a[i - 1] !== b[j - 1])); l = t; } } return p[b.length]; }
  /* "Kaloleni 1,2,3" is one entry, and answers to Kaloleni 1, Kaloleni 2 and Kaloleni 3 as well */
  function hit(q, name) { if (q.length < 2) return 0; var m = /^(.*?)\s*(\d+(?:\s*,\s*\d+)+)$/.exec(name); if (m) return Math.max.apply(null, m[2].split(',').map(function (x) { return hit(q, m[1] + ' ' + x.trim()); }).concat(q.indexOf(fold(name)) === 0 ? 1 : 0)); var n = fold(name), w = n.split(' '); var g = n.replace(/ /g, ''), u = q.replace(/ /g, ''); if ((' ' + n).indexOf(' ' + q) >= 0 || g.indexOf(u) === 0) return 1; if (g.indexOf(u) >= 0) return .7; if (q.length < 4) return 0; var k = q.length > 6 ? 2 : 1; return w.concat([n]).some(function (x) { return x.length > 3 && Math.min(off(q, x), off(q, x.slice(0, q.length))) <= k; }) ? .5 : 0; }
  var q = $('[data-q]');
  function search() {
    var v = fold(q.value), num = /^\d+$/.test(q.value.trim()) ? +q.value : 0, n = 0, last = '', score = {}; near = []; Z.forEach(function (z) { score[z.id] = !v ? 1 : num ? +(z.n === num) : Math.max.apply(null, [z.name].concat(z.areas.map(function (a) { return a.name; })).map(function (x) { return hit(v, x); })); }); var top = Math.max.apply(null, Z.map(function (z) { return score[z.id]; }).concat(0));
    all('.hm-z', list).forEach(function (l) { var id = l.id.slice(5), s = top && score[id] === top; l.hidden = !s; if (s) { n++; last = id; if (v) near.push(id); } var p = $('p', l), z = by[id]; if (p && z) p.innerHTML = z.areas.map(function (a) { return v && !num && hit(v, a.name) === top ? '<mark>' + esc(a.name) + '</mark>' : esc(a.name); }).join(', '); });
    $('[data-none]').hidden = !!n; S.classList.toggle('is-asked', !!v); tell.textContent = v && n ? (n === 1 ? 'Your neighbourhood is in Zone ' + by[last].n + ', ' + by[last].name + '.' : n + ' zones match.') : ''; if (v && n === 1 && fold(by[last].name).indexOf(v) >= 0) tell.textContent = 'Zone ' + by[last].n + ', ' + by[last].name + '.'; if (v) low(false); mark(); tidy(); return n === 1 ? last : '';
  }

  /* ---------- near me */
  function dist(a, z) { var R = 6371, r = Math.PI / 180, one = function (p) { var x = Math.sin((p[0] - a.lat) * r / 2), y = Math.sin((p[1] - a.lng) * r / 2); return 2 * R * Math.asin(Math.sqrt(x * x + Math.cos(a.lat * r) * Math.cos(p[0] * r) * y * y)); }; return Math.min.apply(null, [z.at].concat(z.areas.filter(function (b) { return b.at; }).map(function (b) { return b.at; })).map(one)); }
  function say(km) { return km < 1 ? 'less than 1 km' : 'about ' + (km < 10 ? Math.round(km * 2) / 2 : Math.round(km)) + ' km'; }
  function noPlace(t) { tell.textContent = t; low(false); if (small.matches) { q.scrollIntoView({ block: 'nearest' }); } q.focus({ preventScroll: true }); }
  var locating = false;
  function busy(on) { locating = on; S.classList.toggle('is-locating', on); all('[data-near]').forEach(function (b) { if (on) b.setAttribute('aria-busy', 'true'); else b.removeAttribute('aria-busy'); }); }
  function locate() {
    if (!arrived) { pend = 'near'; if (ready || mode === 'flat') arrive(true); else started = true; return; } if (locating) return; close(true); view('map');
    if (!navigator.geolocation) { noPlace('This browser cannot share a location. Search for your neighbourhood instead.'); return; } busy(true); tell.textContent = 'Finding the zones close to you.';
    navigator.geolocation.getCurrentPosition(function (p) {
      busy(false); here = { lat: p.coords.latitude, lng: p.coords.longitude, good: p.coords.accuracy <= 1500 }; q.value = ''; search(); var o = P.map(function (z) { return { z: z, km: dist(here, z) }; }).sort(function (a, b) { return a.km - b.km; });
      if (!o.length || o[0].km > 30) { here = null; noPlace('You seem to be outside Nakuru just now. Search for a neighbourhood, or choose a zone.'); return; }
      o = o.slice(0, 3); near = o.map(function (x) { return x.z.id; }); var good = here.good;
      all('.hm-z', list).forEach(function (l) { var i = near.indexOf(l.id.slice(5)), e = $('.hm-km', l); if (e) e.remove(); l.style.order = i < 0 ? '' : i - 5; if (i >= 0 && good) { e = d.createElement('i'); e.className = 'hm-km'; e.textContent = say(o[i].km).replace(/^./, function (c) { return c.toUpperCase(); }) + ' away'; $('h3', l).after(e); } });
      tell.textContent = o[0].z.name + ' looks closest to you. ' + (good ? 'Distances are to the neighbourhood, not to a house.' : 'Your device gave only a rough position, so check the neighbourhoods too.'); low(false); $('.hm-scroll').scrollTop = 0; mark();
      if (mode === 'gl') { var b = [[here.lng, here.lat], [here.lng, here.lat]]; o.forEach(function (x) { var a = x.z.at; b = [[Math.min(b[0][0], a[1]), Math.min(b[0][1], a[0])], [Math.max(b[1][0], a[1]), Math.max(b[1][1], a[0])]]; }); if (!you) { var y = d.createElement('i'); y.className = 'hm-you'; y.setAttribute('role', 'img'); y.setAttribute('aria-label', 'You are about here'); you = new M.Marker({ element: y }); } you.setLngLat([here.lng, here.lat]).addTo(map); setTimeout(function () { frame(b, small.matches ? 40 : 120, 14, still ? 0 : 1200); }, 40); } else flatTo(o[0].z.at, 1.8);
    }, function (e) { busy(false); noPlace(e.code === 1 ? 'That is fine, we have not used your location. Type your neighbourhood or choose a zone from the list.' : 'Your location could not be found just now. Type your neighbourhood or choose a zone from the list.'); }, { enableHighAccuracy: false, timeout: 12000, maximumAge: 60000 });
  }
  var you = null;

  /* ---------- asking to join */
  var dlg = $('#join'), form = $('form', dlg), done = $('[data-done]', dlg), from = null, SEL = $('#hm-zone');
  function join(id, el) {
    var z = by[id]; from = el; done.hidden = true; form.hidden = false; $('.hm-status', form).textContent = ''; SEL.value = z ? id : id === 'any' ? 'any' : ''; $('[data-pickzone]', form).hidden = !!z; var f = $('[data-for]', form); f.hidden = !z; f.innerHTML = z ? '<b>' + z.n + '</b>' + esc(z.name) + '<button type="button" data-change>Change</button>' : '';
    $('#jt').textContent = z ? 'Join This Home Church' : 'Get connected'; if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); } d.documentElement.classList.add('hm-lock'); form.scrollTop = 0; $('#jt').focus({ preventScroll: true }); token();
  }
  function shut() { dlg.close ? dlg.close() : dlg.removeAttribute('open'); }
  dlg.addEventListener('close', function () { d.documentElement.classList.remove('hm-lock'); if (from && from.isConnected) from.focus({ preventScroll: true }); });
  dlg.addEventListener('click', function (e) { if (e.target === dlg) { var r = dlg.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) shut(); } });
  var tok = null; function token() { return tok || (tok = fetch('api/csrf.php', { cache: 'no-store', credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { return j.token; }).catch(function (e) { tok = null; throw e; })); }
  function bad(n, m) { var i = form.elements[n], e = i && d.getElementById(i.id + '-e'); if (!e) return; e.textContent = m || ''; if (m) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid'); }
  function check(n) {
    var i = form.elements[n], v = i.value.trim(), m = ''; if (i.required && !v) m = n === 'zone' ? 'Please choose a zone.' : 'Please fill this in.'; else if (n === 'phone' && v && !/^\+?\d{9,15}$/.test(v.replace(/[\s().-]/g, ''))) m = 'Please check the phone number.'; else if (n === 'email' && v && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) m = 'Please check the email address.'; else if (n === 'email' && !v && form.elements.contact_by && form.elements.contact_by.value === 'email') m = 'Please add your email, or choose another way.';
    bad(n, m); return !m;
  }
  var names = all('.sv-f :is(input,select,textarea)', form).map(function (i) { return i.name; });
  form.addEventListener('focusout', function (e) { if (names.indexOf(e.target.name) >= 0 && (e.target.value || e.target.getAttribute('aria-invalid'))) check(e.target.name); });
  form.addEventListener('submit', function (e) {
    e.preventDefault(); var b = $('[type=submit]', form), st = $('.hm-status', form), ok = names.map(check); if (b.getAttribute('aria-busy') === 'true') return;
    if (ok.indexOf(false) >= 0) { st.textContent = 'Please check the highlighted answers.'; var n = names[ok.indexOf(false)]; if (n === 'zone') $('[data-pickzone]', form).hidden = false; form.elements[n].focus(); return; }
    b.setAttribute('aria-busy', 'true'); st.textContent = ''; var fd = new FormData(form), zid = SEL.value;
    token().then(function (t) { fd.append('csrf', t); return fetch(form.action, { method: 'POST', body: fd, credentials: 'same-origin' }); }).then(function (r) { return r.json().then(function (j) { return { s: r.status, j: j }; }); }).then(function (r) {
      if (r.s === 200 && r.j.saved) { var z = by[zid]; form.reset(); form.hidden = true; done.hidden = false; $('[data-done-zone]').hidden = !z; $('[data-done-zone]').innerHTML = z ? '<b>' + z.n + '</b>' + esc(z.name) + ' Home Church' : ''; $('[data-done-msg]').textContent = r.j.message; $('h2', done).focus(); return; }
      if (r.s === 403) tok = null; if (r.j.fields) Object.keys(r.j.fields).forEach(function (n) { bad(n, r.j.fields[n]); }); st.textContent = r.j.error || 'We could not save this, so nothing was sent. Please try again.';
    }).catch(function () { st.textContent = 'We could not reach the church’s website, so nothing was sent. Check your connection and try again.'; }).then(function () { b.removeAttribute('aria-busy'); });
  });

  /* ---------- presses */
  function start(e) { started = true; if (still || mode === 'flat') { if (ready || mode === 'flat') arrive(true); } else journey(); }
  function toStage(focus) { S.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' }); if (focus) S.focus({ preventScroll: true }); }
  d.addEventListener('click', function (e) {
    var a = e.target.closest('a,button'); if (!a) return; var h = function (n) { return a.hasAttribute(n); };
    if (h('data-join')) { e.preventDefault(); join(a.getAttribute('data-join'), a); } else if (h('data-close')) shut(); else if (h('data-change')) { $('[data-pickzone]', form).hidden = false; $('[data-for]', form).hidden = true; $('#jt').textContent = 'Join a Home Church'; SEL.focus(); }
    else if (h('data-near')) { e.preventDefault(); if (!S.contains(a)) toStage(); locate(); } else if (h('data-explore')) { e.preventDefault(); toStage(true); setTimeout(start, 900); }
    else if (a.getAttribute('href') === '#explore') { e.preventDefault(); toStage(true); if (!arrived) start(); }
    else if (h('data-start')) start(); else if (h('data-skip')) { if (ready || mode === 'flat') arrive(true); else useFlat(); } else if (h('data-zone') && !a.classList.contains('hm-pin')) { e.preventDefault(); open(a.getAttribute('data-zone')); } else if (h('data-back')) close(); else if (h('data-view')) { view(a.getAttribute('data-view')); if (!arrived) arrive(true); }
    else if (a === grip) low(!panel.classList.contains('is-low')); else if (h('data-in') || h('data-out')) { var k = h('data-in') ? 1 : -1; if (mode === 'gl') map.zoomTo(map.getZoom() + k * .9, { duration: still ? 0 : 350, padding: pad() }); else { var r = room(), cx = r.left + (r.w - r.left) / 2, cy = (r.h - r.bottom) / 2, o = F.k; F.k = Math.max(flatFit() * .9, Math.min(2.4, F.k * (k > 0 ? 1.5 : 1 / 1.5))); F.x = cx - (cx - F.x) * F.k / o; F.y = cy - (cy - F.y) * F.k / o; flatDraw(); } } else if (h('data-reset')) { near = []; q.value = ''; here = null; if (you) you.remove(); all('.hm-z', list).forEach(function (l) { l.style.order = ''; var x = $('.hm-km', l); if (x) x.remove(); }); search(); sel ? close() : whole(); } else if (h('data-again')) again();
  });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && sel && !dlg.open) close(); });
  q.addEventListener('input', search); q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { var o = search(); if (o) open(o); } }); q.addEventListener('focus', function () { if (small.matches) low(false); });
  var y0 = null; grip.addEventListener('pointerdown', function (e) { y0 = e.clientY; }); addEventListener('pointerup', function (e) { if (y0 !== null && Math.abs(e.clientY - y0) > 24) { var down = e.clientY > y0; if (sel && down) close(); else low(down); } y0 = null; });
  var rs = 0, wide = innerWidth; addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(function () { top(); if (mode === 'gl' && map) { map.resize(); if (!arrived && !run) { map.setPadding(pad()); map.jumpTo({ zoom: earthZoom() }); } else if (arrived && !sel) whole(0); else if (arrived && wide !== innerWidth && by[sel].at) hold(by[sel], 0); wide = innerWidth; } else if (mode === 'flat') sel && by[sel].at ? flatTo(by[sel].at, 2.2) : flatAll(); ring(); }, 180); });

  /* ---------- the ring of people settles into the globe's place as the page moves */
  var R = $('[data-ring]'), rt = 0;
  function ring() {
    rt = 0; if (!R || still) return; R.style.transform = ''; if (arrived) { R.style.opacity = ''; return; } var a = R.getBoundingClientRect(), s = S.getBoundingClientRect(), vh = innerHeight, p = Math.max(0, Math.min(1, 1 - (s.top - (d.querySelector('.site-header') || { offsetHeight: 0 }).offsetHeight) / (vh * .95)));
    if (p <= 0 || p > 1.2) { R.style.opacity = ''; return; } var r = room(), D = Math.min(r.w - r.left, r.h - r.bottom) * (small.matches ? .9 : .8), cx = s.left + r.left + (r.w - r.left) / 2 - (small.matches ? 0 : 12), cy = s.top + (r.h - r.bottom) / 2, u = Math.min(1, p / .62), e = u * u * (3 - 2 * u);
    R.style.transform = 'translate(' + (cx - a.left - a.width / 2) * e + 'px,' + (cy - a.top - a.height / 2) * e + 'px) scale(' + (1 + (D / a.width - 1) * e) + ')'; R.style.opacity = ready ? Math.max(0, 1 - Math.max(0, p - .6) * 3.4) : 1 - .4 * p;
  }
  addEventListener('scroll', function () { if (!rt) rt = requestAnimationFrame(ring); }, { passive: true });

  /* ---------- begin */
  var hd = $('.site-header'), top = function () { S.style.setProperty('--hm-top', (hd ? hd.offsetHeight : 0) + 'px'); }; top();
  S.classList.add('is-js'); S.setAttribute('data-view', 'map');
  if (!still) { fly.hidden = false; at('earth'); }
  var want = (/^#zone-([a-z0-9-]+)$/.exec(location.hash) || [])[1]; if (want && by[want]) pend = want;
  if ('IntersectionObserver' in window) {
    var near1 = new IntersectionObserver(function (x) { if (x[0].isIntersecting) { near1.disconnect(); load(); } }, { rootMargin: '900px 0px' }); (d.readyState === 'complete' ? Promise.resolve() : new Promise(function (r) { addEventListener('load', r); })).then(function () { near1.observe(S); });
    /* the journey begins by itself once most of the globe is in view, unless someone has taken hold of it */
    var t1 = 0; new IntersectionObserver(function (x) { seen = x[0].isIntersecting; clearTimeout(t1); if (x[0].intersectionRatio > .7 && !arrived) t1 = setTimeout(function () { if (!held && !run) start(); }, 900); }, { threshold: [0, .3, .72] }).observe(S);
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { threshold: .15 }); all('.hm-why,.hm-ways,.hm-end').forEach(function (s) { io.observe(s); });
  } else { all('.hm-why,.hm-ways,.hm-end').forEach(function (s) { s.classList.add('in'); }); load(); }
  /* a shared link to one zone opens on the map, once the browser has finished its own jump */
  if (pend) { started = true; var land = function () { S.scrollIntoView({ behavior: 'instant', block: 'start' }); }; land(); addEventListener('load', function () { setTimeout(land, 80); }); }
})();
