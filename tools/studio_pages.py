"""Sections built from the parts of the customised LCC emblem (cross, twin spires, open book, unfinished ring).

welcome_ring, family, identity, conference: home page. about_open, anatomy: about.html. visit: visit.html.
Styles: assets/css/studio.css (class .sd, sizes itself, fluid.py never touches it). Motion: assets/js/studio.js.
The ring emblem of Deliverance Church International stays the logo; this drawing is artwork only.
Record: research/studio-2026/ (not deployed).
"""
import datetime, html

e = lambda s: html.escape(str(s), quote=True)
P, L, J, V = "assets/photos/", "assets/img/loop/", "assets/img/loop-journey/", "assets/img/events/"
GO = '<span aria-hidden="true">→</span>'
_half = lambda s: f'{s}<g transform="matrix(-1 0 0 1 1254 0)">{s}</g>'
_ring = lambda s, cls: f'<g class="{cls} l">{s}</g><g transform="matrix(-1 0 0 1 1254 0)"><g class="{cls} r">{s}</g></g>'
RING = '<path class="e-b" d="M615 125C360 152 155 335 155 575c0 122 70 232 178 282C258 780 220 690 220 590 220 385 372 236 615 125Z"/>'
GOLD = '<path class="e-g" d="M236 500C278 312 436 186 627 186v39C458 225 306 332 236 500Z"/>'
FOOT = '<path class="e-g" d="M150 575c0 116 32 222 86 302l95-17C226 806 160 700 150 575Z"/>'
BOOK = '<path class="e-b" d="M130 943C300 838 512 850 627 1002v42C512 910 300 884 130 943Z"/><path class="e-g" d="M180 937c150-14 320 20 436 116C500 992 330 952 180 937ZM300 872c128-20 262 16 327 93v37C552 902 430 866 300 872Z"/>'
SPIRES = '<path class="e-n" d="M583 537v314H347z"/><path class="e-b" d="M583 537 411 851h-64z"/><path class="e-n" d="M672 485v366h265z"/><path class="e-b" d="m672 485 265 366h-60z"/>'
CROSS = '<path class="e-c" d="M601 290h52v95h153v51H653v389h-52V436H448v-51h153z"/>'


def emblem(cls=""):
    return (f'<svg class="em {cls}" viewBox="110 105 1034 968" aria-hidden="true" focusable="false"><g data-part="ring">{_ring(RING + GOLD + FOOT, "em-ring")}<g class="em-spires">{SPIRES}</g></g>'
            f'<g data-part="cross"><g class="em-cross">{CROSS}</g></g><g data-part="book"><g class="em-book">{_half(BOOK)}</g></g></svg>')


def welcome_ring():
    """The emblem's ring opened wide over the welcome; its two halves never meet, like the Loop."""
    half = ('<path class="wc-out" d="M0 0H706V10C330 8 10 30-60 230H0Z"/><g class="wc-band"><path class="e-b" d="M706 10C330 8 10 30-60 230V760C-40 210 150 20 706 10Z"/>'
            '<path class="e-g" d="M200 120C90 200 0 340-60 700V820C0 420 80 215 200 120Z"/></g>')
    return (f'<svg class="wc-ring" viewBox="0 0 1440 800" preserveAspectRatio="none" aria-hidden="true" focusable="false">{half}<g transform="matrix(-1 0 0 1 1440 0)">{half}</g></svg>')


def pic(stem, sizes_px, alt, sizes, ratio, cls="", eager=False):
    big = sizes_px[-1]
    return (f'<img{f" class={cls}" if cls else ""} src="{stem}-{big}.webp" srcset="{", ".join(f"{stem}-{w}.webp {w}w" for w in sizes_px)}" sizes="{sizes}" width="{big}" height="{round(big * ratio[1] / ratio[0])}" '
            f'alt="{e(alt)}"{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


def identity(C):
    mission = e(C["site"]["mission"])
    for w in ("bring", "empower", "commission"):
        mission = mission.replace(w, f"<em>{w}</em>")
    return f"""<section class="sd sd-id" aria-labelledby="about-h" data-in>
 <div class="sd-id-t"><h2 id="about-h" class="eyebrow">Our mission</h2>
  <p class="sd-say">{mission}</p><p><a class="btn btn-clay" href="about.html">About LCC</a></p>
  <div class="sd-pastor"><img src="{P}rev-elijah-mwangi-480.webp" alt="Rev. Elijah Mwangi" width="480" height="480" loading="lazy" decoding="async">
   <div><h3>Rev. Elijah Mwangi</h3><p>Lead Pastor. Leads Life Celebration Centre and convenes the annual Cutting Edge Conference.</p><p class="sd-links"><a href="leadership.html">Meet our leadership</a><a href="sermons.html">Watch his messages</a></p></div></div>
 </div>
 {emblem("em-build")}
</section>"""


def conference(C):
    c = C["conference"]
    start = datetime.date.fromisoformat(next(x["start"] for x in C["events"] if x["slug"] == "cutting-edge-2027"))
    days = ""
    for i in range(6):
        d, p = start + datetime.timedelta(days=i), c["programme"][0 if i == 0 else 2 if i == 5 else 1]
        days += f'<li><b>{d.day}</b><span>{d:%a}<br>{d:%B}</span><p>{e(p["what"])}</p></li>'
    who = "".join(f'<li><b>{e(s["name"])}</b> <span>{e(s["from"])}</span></li>' for s in c["speakers"])
    unit = lambda k, w: f'<span><b data-cd="{k}">--</b> <small>{w}</small></span>'
    return f"""<section class="sd sd-conf" aria-labelledby="conf-h" data-in>
 <div class="sd-conf-h"><h2 id="conf-h">Cutting Edge Conference <em>2027</em></h2>
  <div><p class="sd-theme">{e(c['theme'])}</p><p>Six days of evangelism, teaching and preaching at LCC, Freehold, Nakuru. {e(c['dates'])}.</p>
   <p class="btn-row"><a class="btn btn-sun" href="{e(c['register'])}" rel="noopener" target="_blank">Register on the official site</a><a class="btn btn-ghost-light" href="conference.html">Programme &amp; speakers</a></p></div></div>
 <ol class="sd-days">{days}</ol>
 <div class="sd-conf-f"><ul aria-label="Speakers">{who}</ul>
  <div class="countdown sd-cd" data-countdown="2027-03-30T08:00:00+03:00" aria-label="Time until Cutting Edge Conference 2027">{unit("d", "days")}{unit("h", "hours")}{unit("m", "min")}{unit("s", "sec")}</div></div>
</section>"""


# ---------------------------------------------------------------- home: the ministries, one family on one baseline
# Each links to its own part of ministries.html (tools/ministries_page.py, which holds the evidence and the photographs).
def _six(k, small, big, name, h, alt):
    return f'<img src="assets/img/six/{k}-{name}.webp" srcset="assets/img/six/{k}-{small}.webp {small}w, assets/img/six/{k}-{name}.webp {big}w" sizes="(max-width:760px) 60vw, 46vw" width="{big}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'


FAMILY = [
    ("eagles", "eagles", "Eagles", "Men", _six("eagles-two", 760, 1500, 1500, 1000, "Two men in suits talk in the church grounds")),
    ("daughters", "daughters-of-faith", "Daughters of Faith", "Women", _six("women-six", 760, 1500, 1500, 1000, "Women from LCC stand arm in arm, smiling")),
    ("youth", "youth-ablaze", "Youth Ablaze", "Young people", _six("youth-dance", 760, 1500, 1500, 1000, "Young people dance on the grass at a retreat")),
    ("kids", "kingdom-kids", "Kingdom Kids", "Children", _six("kids-stage", 760, 1500, 1500, 984, "Children in white shirts and gloves lift their hands on stage")),  # parents' consent confirmed by the site owner, 28 December 2026
    ("evan", "evangelism", "Evangelism", "Outreach", _six("evan-market", 760, 1365, 1500, 2048, "An LCC member talks with a trader at a market")),
    ("edm", "mission-and-discipleship", "Mission and Discipleship", "EDM", _six("edm-truck", 800, 1900, 1900, 1178, "The LCC mission truck on the road at dusk")),
]


def family():
    li = "".join(f'<li class="fm-{k}"><a href="ministries.html#{a}"><figure>{im}</figure><h3>{e(n)}</h3><p>{e(w)}</p></a></li>' for k, a, n, w, im in FAMILY)
    return f"""<section class="sd sd-fam" aria-labelledby="fam-h2" data-in>
 <svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute"><clipPath id="sd-book" clipPathUnits="objectBoundingBox"><path d="M0 .1C.17-.03.4-.02.5.14.6-.02.83-.03 1 .1V1H0Z"/></clipPath></svg>
 <div class="sd-fam-h"><h2 id="fam-h2">One family, <em>standing together</em></h2><p>Whatever your age or stage, there are people here to stand beside you.</p></div>
 <ul>{li}</ul>
</section>"""


# ---------------------------------------------------------------- about
def about_open(C):
    return f"""<section class="sd sd-ab" aria-labelledby="ab-h">
 <h1 id="ab-h">We’re Life Celebration <em>Centre.</em></h1>
 <svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute"><clipPath id="sd-page" clipPathUnits="objectBoundingBox"><path d="M0 0H1V.8C.82.68.59.72.5 1 .41.72.18.68 0 .8Z"/></clipPath></svg>
 <figure>{pic(P + "worship-team-cross", [640, 1280, 1920], "The worship team sings and dances on the LCC stage beneath the cross", "100vw", (1921, 1201), eager=True)}</figure>
 <div class="sd-ab-t"><p>{e(C["about"]["intro"])}</p><p class="sd-vision">{e(C["site"]["vision"])}.</p></div>
</section>"""


def anatomy():
    rows = [("cross", "To bring individuals to Christ,", "Through worship, the preaching of the Word and evangelism, in Nakuru and beyond."),
            ("book", "empower them for ministry to God,", "Teaching, small groups and places to serve, so that every believer can minister to God and to people."),
            ("ring", "and commission them as ambassadors of His love in their community.", "Faith that is carried into homes, workplaces and streets, and on to the nations.")]
    li = "".join(f'<li data-for="{k}"><h3 class="sd-line">{e(q)}</h3><p>{e(t)}</p></li>' for k, q, t in rows)
    return f"""<section class="sd sd-an" aria-labelledby="ab-m-h" data-an>
 {emblem()}
 <div><h2 id="ab-m-h">Our mission</h2><ol>{li}</ol></div>
</section>"""


# ---------------------------------------------------------------- visit
def visit(C, steps, services):
    ct, so = C["contact"], C["social"]
    sun = "".join(f'<div><dt>{e(i["name"])}</dt><dd><b>{e(i["time"].split(" ")[0])}</b> <span>to {e(i["time"].split(" – ")[-1])}</span></dd></div>' for i in C["services"]["items"] if i["day"] == "Sunday")
    gmap = f'https://www.google.com/maps/search/?api=1&amp;query={e(ct["maps_query"]).replace(" ", "+")}'
    st = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in steps)
    return f"""
<section class="sd sd-vh" aria-labelledby="visit-h">
 <div class="sd-vh-t"><h1 id="visit-h">A warm welcome in the heart of <em>Nakuru</em></h1>
  <p>Heartfelt worship, prayer and a message from the Bible. Our ushers will help you find a seat: simply come and be with us.</p>
  <dl class="sd-sun" aria-label="Every Sunday">{sun}</dl>
  <p class="sd-act"><a class="btn btn-clay" href="{gmap}" rel="noopener" target="_blank">Get directions</a><a class="btn" href="tel:{e(ct['phone_intl'])}">Call {e(ct['phone'])}</a></p></div>
 <figure>{pic(P + "courtyard-after-service", [640, 1280, 1920], "Church members gather in the courtyard after a Sunday service at LCC", "(max-width:760px) 100vw, 60vw", (1920, 1280), eager=True)}</figure>
</section>

<section class="sd sd-first" id="first-sunday" aria-labelledby="steps-h" data-in>
 <h2 id="steps-h">Your first Sunday, <em>one step at a time</em></h2>
 <div class="sd-walk"><svg class="sd-arc" viewBox="0 0 1440 170" aria-hidden="true" focusable="false"><path pathLength="1" d="M-10 162Q720-126 1450 162"/></svg>
 <ol>{st}</ol></div>
</section>

<section class="sd sd-meet" aria-labelledby="meet-h">
 <figure>{pic(P + "handshake-welcome", [640, 1280], "Two people shake hands outside the church", "(max-width:760px) 40vw, 34vw", (1280, 853))}</figure>
 <div><h2 id="meet-h">When we meet</h2><p class="sd-lede">A house of prayer for the seeking, the weary, and anyone who wants to belong.</p>{services}</div>
</section>

<section class="sd sd-verse" aria-label="Scripture">
 <blockquote><p>I was glad when they said unto me, Let us go into the house of the LORD.</p><footer>Psalm 122:1, KJV</footer></blockquote>
 <p><a class="btn btn-ghost-light" href="{e(so['youtube_live'])}" rel="noopener" target="_blank">Watch a service online first<span class="sr-only"> (opens YouTube)</span></a></p>
</section>

<section class="sd sd-find" id="find-us" aria-labelledby="find-h">
 <div class="sd-find-t"><h2 id="find-h">General Kariba Street, Freehold, <em>Nakuru</em></h2><p>{e(ct['postal'])}</p>
  <ul><li><a href="{gmap}" rel="noopener" target="_blank">Open in Google Maps</a></li><li><a href="tel:{e(ct['phone_intl'])}">Call {e(ct['phone'])}</a></li><li><a href="contact.html#prayer">Send a prayer request</a></li></ul>
  <figure>{pic(P + "conquerors-entrance", [640, 1280, 1920], "Members outside the Conquerors entrance of the church after service", "(max-width:760px) 100vw, 46vw", (1920, 1280))}</figure></div>
 <div class="sd-form" id="enquiry"><h2 id="enq-h">Tell us you’re <em>coming.</em></h2>
  <p>Ask a question or tell us when you plan to come, and the church office will get back to you. If you would rather talk, call <a href="tel:{e(ct['phone_intl'])}">{e(ct['phone'])}</a>.</p>
  <form class="form" action="api/submit.php" method="post" data-form="visit" novalidate aria-labelledby="enq-h">
   <input type="hidden" name="type" value="visit">
   <div class="field"><label for="v-name">Your name</label><input id="v-name" name="name" autocomplete="name" required maxlength="100"></div>
   <div class="field"><label for="v-reply">Email or phone</label><input id="v-reply" name="reply" required maxlength="120"></div>
   <div class="field"><label for="v-msg">Questions, or when you plan to come</label><textarea id="v-msg" name="message" required maxlength="3000"></textarea></div>
   <div class="hp" aria-hidden="true"><label for="v-web">Website</label><input id="v-web" name="website" tabindex="-1" autocomplete="off"></div>
   <button class="btn btn-clay" type="submit">Send</button>
   <div class="form-status" role="status" aria-live="polite"></div>
  </form></div>
</section>
"""
