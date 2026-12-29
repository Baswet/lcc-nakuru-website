"""The Loop (loop.html): the turning ring at the top and the seven sections of the journey.
The words come from LOOP / LOOP_MORE in build.py. Used by loop.html only; the home and About pages keep the shared ring."""
import html, math
e = lambda s: html.escape(str(s), quote=True)
J = "assets/img/loop-journey/"
R0, LEAD = 305, 52  # ring radius, and the angle (from the top, clockwise) where a photograph comes closest
# photograph, angle on the ring, diameter, what it shows. Read clockwise it is the seven steps: someone is met where they are, prays,
# attends, belongs, grows and serves, and then goes out to the next person. The four new crops are listed in research/loop-love/REPORT.md.
RING = [("one", 0, 220, "An LCC member and a market trader stand together, smiling, during the Rongai mission"),
        ("b", 57, 128, "A young woman prays with folded hands"),
        ("c", 112, 194, "The congregation gathers before the stage and cross at LCC"),
        ("embrace", 173, 214, "Two church members embrace in the courtyard"),
        ("word", 237, 150, "A woman takes notes from the Bible during a service"),
        ("serve", 300, 172, "A volunteer in an apron serves refreshments after the service")]


def ring_at(a, d, rot):  # the same sum as in site.js
    t = (a + rot) % 360
    off = abs((t - LEAD + 180) % 360 - 180)
    k = 1 + .1 * (0 if off > 60 else (1 + math.cos(math.radians(off * 3))) / 2)
    r = R0 + (d * k - 150) * .3
    return r * math.sin(math.radians(t)), -r * math.cos(math.radians(t)), k


def ring(head, sub, ref):
    ph = ""
    for f, a, d, alt in RING:
        x, y, k = ring_at(a, d, LEAD)
        ph += (f'<button class="lr-o" type="button" data-a="{a}" data-d="{d}" aria-pressed="{"true" if a == 0 else "false"}" style="--d:{d};--x:{x:.1f};--y:{y:.1f};--k:{k:.3f}">'
               f'<img src="assets/img/loop-ring/{f}-300.webp" srcset="assets/img/loop-ring/{f}-300.webp 300w, assets/img/loop-ring/{f}-600.webp 600w" sizes="(max-width: 900px) 26vw, {round(d * 1.1 / 14.4)}vw" alt="{e(alt)}" width="600" height="600" decoding="async" draggable="false"></button>')
    return f"""<section class="lr" aria-labelledby="lp-h" data-lr>
 <div class="lr-stage">
  <div class="lr-deep" aria-hidden="true"></div>
  <div class="lr-band" aria-hidden="true"></div>
  <div class="lr-set" role="group" aria-label="Photographs from life at LCC. Choose one to bring it closer, or use the arrow keys to turn the ring.">{ph}</div>
  <h1 id="lp-h">{head}</h1>
 </div>
 <div class="lr-say"><p>{e(sub)} <cite>{e(ref)}</cite></p><a class="btn btn-ring" href="#encounter">Walk through the Loop</a></div>
 <button class="lr-hold" type="button" aria-pressed="false" aria-label="Pause the ring"><svg class="pause" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2h3.5v12H3zM9.5 2H13v12H9.5z"/></svg><svg class="go" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2l9 6-9 6z"/></svg></button>
</section>"""


def im(name, small, big, w, h, sizes, alt="", cls=""):
    return f'<img{f" class={cls}" if cls else ""} src="{J}{name}-{small}.webp" srcset="{J}{name}-{small}.webp {small}w, {J}{name}-{big}.webp {big}w" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">'


def journey(LOOP, MORE, svg, mission, sunday, video):
    L = {s["k"]: s for s in LOOP}
    M = {k: dict(zip(("wide", "inset", "text", "acts", "cta"), v)) for k, v in MORE.items()}
    dl = lambda k: "<dl>" + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in M[k]["acts"]) + "</dl>"
    cta = lambda k, c: f'<a class="btn {c}" href="{M[k]["cta"][0]}">{e(M[k]["cta"][1])}</a>'
    ref = lambda k: f'<p class="lj-ref">{svg(L[k]["ic"])}<span>{e(L[k]["ref"])}</span></p>'

    enc = f"""<section class="lj lj-enc" id="encounter" aria-labelledby="lj-1">
 <div class="lj-run" data-lj="pin"><div class="lj-pin">
  <div class="lj-door"><picture><source media="(max-width: 760px)" srcset="{J}arms-tall-520.webp 520w, {J}arms-tall-900.webp 900w" sizes="180vw"><img src="{J}arms-1000.webp" srcset="{J}arms-1000.webp 1000w, {J}arms-2048.webp 2048w" sizes="100vw" alt="{e(M["encounter"]["inset"])}" width="2048" height="1365" loading="lazy" decoding="async"></picture></div>
  <div class="lj-enc-t"><h2 id="lj-1"><span>Encounter</span> <span>God</span></h2>{ref("encounter")}</div>
 </div></div>
 <div class="lj-enc-c"><p class="lj-say">{e(M["encounter"]["text"])}</p><p class="lj-more">{e(L["encounter"]["x"])}</p>
  <figure class="lj-crowd" data-lj="in">{im("crowd", 800, 1600, 2048, 1365, "(max-width: 760px) 92vw, 52vw", M["encounter"]["wide"])}</figure>
  {dl("encounter")}{cta("encounter", "btn-ghost-light")}</div>
</section>"""

    a = M["grow"]["acts"]
    leaf = lambda c, i, img: f'<figure class="lj-leaf {c}"><div>{img}</div><figcaption><b>{e(a[i][0])}</b><span>{e(a[i][1])}</span></figcaption></figure>'
    grow = f"""<section class="lj lj-grow" id="grow" aria-labelledby="lj-2">
 <div class="lj-hill" data-lj="in" aria-hidden="true"></div>
 <div class="lj-run" data-lj="track"><div class="lj-pin"><div class="lj-track">
  <svg class="lj-vine" viewBox="0 0 3480 820" preserveAspectRatio="none" fill="none" aria-hidden="true"><path pathLength="1" d="M-40 760C260 800 520 780 700 640S930 300 1180 330s230 380 520 370 270-440 560-430 90 300 200 420 370 40 430-60 480 40 660-60"/></svg>
  <div class="lj-grow-t"><h2 id="lj-2">Grow in <em>Christ</em></h2>{ref("grow")}<p>{e(M["grow"]["text"])}</p></div>
  {leaf("l1", 0, im("notes", 700, 1300, 1322, 752, "(max-width: 760px) 88vw, 44vw", L["grow"]["alt"][5]))}
  {leaf("l2", 1, im("friends", 600, 1200, 1720, 1365, "(max-width: 760px) 76vw, 36vw", L["grow"]["alt"][2]))}
  {leaf("l3", 2, im("circle", 700, 1500, 2048, 1256, "(max-width: 760px) 92vw, 50vw", L["grow"]["alt"][0]))}
  <div class="lj-leaf l4"><p class="lj-more">{e(L["grow"]["x"])}</p><div>{im("sisters", 600, 1200, 2048, 1365, "(max-width: 760px) 88vw, 40vw", M["grow"]["wide"])}</div>{cta("grow", "btn-solid")}</div>
 </div></div></div>
</section>"""

    S = [("choir", 700, 1400, 2048, 1365, "49% 50%", L["serve"]["alt"][0]), ("courtyard", 700, 1400, 2048, 1365, "72% 50%", L["serve"]["alt"][5]),
         ("lead", 700, 1400, 2048, 1365, "49% 50%", M["serve"]["inset"]), ("media", 500, 1000, 1365, 1577, "44% 40%", L["serve"]["alt"][4]), ("praise", 700, 1400, 2048, 1365, "56% 50%", M["serve"]["wide"])]
    sl = "".join(f'<button type="button" aria-pressed="{"true" if i == 2 else "false"}" style="--i:{i};--f:{f}"><img src="{J}{n}-{s}.webp" srcset="{J}{n}-{s}.webp {s}w, {J}{n}-{b}.webp {b}w" sizes="(max-width: 760px) 92vw, 50vw" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></button>' for i, (n, s, b, w, h, f, alt) in enumerate(S))
    serve = f"""<section class="lj lj-serve" id="serve" aria-labelledby="lj-3">
 <h2 id="lj-3"><span>Serve in</span> <span>Ministry</span></h2>
 <div class="lj-hands" data-lj="in" role="group" aria-label="People serving at LCC. Choose a photograph to open it.">{sl}</div>
 <div class="lj-serve-c">{ref("serve")}<div><p class="lj-say">{e(M["serve"]["text"])}</p><p class="lj-more">{e(L["serve"]["x"])}</p></div>{dl("serve")}{cta("serve", "btn-white")}</div>
</section>"""

    world = f"""<section class="lj lj-world" id="transform" aria-labelledby="lj-4">
 <div class="lj-run" data-lj="pin"><div class="lj-pin"><div class="lj-globe">
  <picture><source media="(max-width: 760px)" srcset="{J}world-tall-560.webp 560w, {J}world-tall-1105.webp 1105w" sizes="120vw"><img src="{J}world-1000.webp" srcset="{J}world-1000.webp 1000w, {J}world-2048.webp 2048w" sizes="110vw" alt="{e(M["transform"]["wide"])}" width="2048" height="1242" loading="lazy" decoding="async"></picture>
  <h2 id="lj-4"><span>Transform</span> <span>Our World</span></h2></div></div></div>
 <div class="lj-world-c"><div><p class="lj-say">{e(M["transform"]["text"])}</p><p class="lj-more">{e(L["transform"]["x"])}</p></div>{ref("transform")}{dl("transform")}{cta("transform", "btn-solid")}</div>
</section>"""

    v = video
    film = f"""<section class="lj lj-film" aria-labelledby="lj-5" data-lj="in">
 <h2 id="lj-5">See LCC <em>in praise</em></h2>
 <div class="lj-reel"><i style="--n:-2"><img src="{J}praise-1-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></i><i style="--n:-1"><img src="{J}praise-2-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></i><i style="--n:1"><img src="{J}praise-3-640.webp" alt="" width="640" height="360" loading="lazy" decoding="async"></i>
  <figure class="video"><div class="frame">{im("praise-cover", 640, 1280, 1280, 720, "(max-width: 760px) 100vw, 66vw")}<button class="play" type="button" data-yt="{e(v["id"])}" aria-label="Play video: {e(v["title"])}"></button><noscript><a href="https://www.youtube.com/watch?v={e(v["id"])}">Watch on YouTube</a></noscript></div><figcaption><b>{e(v["title"])}</b><small>Praise Express · {e(v["published"])}</small></figcaption></figure></div>
 <div class="lj-film-c"><p>Join us for a Praise Express service, recorded live at LCC in October 2026.</p><a class="btn btn-ghost-light" href="sermons.html">Watch more from LCC</a></div>
</section>"""

    m = "“" + e(mission) + "”"
    for k, (words, n) in enumerate((("bring individuals to Christ,", "arms-1000"), ("empower them for ministry to God,", "lead-700"), ("ambassadors of His love", "choir-700"))):
        assert words in m, words
        pill = (f'<span class="lj-pill p{k}" aria-hidden="true"><img src="{J}{n}.webp" alt="" width="700" height="467" loading="lazy" decoding="async"></span>')
        m = m.replace(words, f"{pill} {words}" if k == 2 else f"{words} {pill}")
    why = f"""<section class="lj lj-why" data-lj="in"><p>{m}</p><span>The mission behind the Loop</span></section>"""

    t = "".join(f'<li><b>{e(x["name"])}</b><span>{e(x["time"])}</span></li>' for x in sunday)
    meet = f"""<section class="lj lj-meet" aria-labelledby="lj-7">
 <p class="lj-eye">Come as you are</p><h2 id="lj-7"><span>Let's meet</span> <em>in person.</em></h2>
 <div class="lj-shake" data-lj="in" role="img" aria-label="Two women shake hands and smile outside the church"><i>{im("hands", 900, 2048, 2048, 1372, "(max-width: 760px) 100vw, 76vw")}</i><i>{im("hands", 900, 2048, 2048, 1372, "(max-width: 760px) 100vw, 76vw")}</i></div>
 <div class="lj-meet-c"><p>Sundays at LCC</p><ul>{t}</ul><div class="lj-go"><a class="btn btn-white" href="visit.html">Plan your visit</a><a class="btn btn-ghost-light" href="https://live.lcc.germaineinstitute.ac.ke/">Watch live</a></div></div>
</section>"""
    return f'<div class="lj-w" data-journey>{enc}{grow}{serve}{world}{film}{why}{meet}</div>'
