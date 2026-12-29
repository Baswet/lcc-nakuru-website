"""Child of Destiny, the Community Outreach overview, Books & Publications, and the 2027 calendar and men's sections of events.html.

Facts: data/books.json, data/calendar_2027.json and the church's Child of Destiny brief of 29 December 2026.
Design record, references and concepts: design-audit/. Styles: assets/css/upgrade.css. Behaviour: assets/js/upgrade.js.
"""
import datetime
import html
import json
import pathlib
import random
from departments_page import img, field, GO

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(str(s), quote=True)
D = datetime.date.fromisoformat
BOOKS = json.loads((ROOT / "data/books.json").read_text(encoding="utf-8"))
YEAR = json.loads((ROOT / "data/calendar_2027.json").read_text(encoding="utf-8"))
CSS = '\n<link rel="stylesheet" href="assets/css/upgrade.css">'
JS = '\n<script src="assets/js/upgrade.js" defer></script>'
WELFARE = ("247247", "868989")  # LCC WeCare welfare only, from the church. Never general giving. See research/PAYMENTS.md


def consent(id_, text):
    return f'<div class="sv-f sv-ok"><input type="checkbox" id="{id_}" name="consent" value="yes" required aria-describedby="{id_}-e"><label for="{id_}">{text} <b class="rq">*</b></label><p class="sv-e" id="{id_}-e"></p></div>'


def select(id_, name, label, opts):
    o = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in opts)
    return f'<div class="sv-f"><label for="{id_}">{label} <b class="rq">*</b></label><select id="{id_}" name="{name}" required aria-describedby="{id_}-e"><option value="">Choose one</option>{o}</select><p class="sv-e" id="{id_}-e"></p></div>'


def form(kind, by, inner, button):
    return f"""<div class="up-form"><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate aria-labelledby="{by}"><input type="hidden" name="type" value="{kind}"><div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
 {inner}<p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>{button}</span></button></form>
 <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p></div></div>"""


# ---------------------------------------------------------------- Child of Destiny: a school exercise book
def tile():
    """One hundred pen marks, in twenty groups of five. Repeated, it draws every number on the page to the same scale."""
    r, d = random.Random(7), ""
    for g in range(20):
        x, y = 4 + (g % 10) * 20, 5 + (g // 10) * 21
        for j in range(4):
            d += f"M{x + j * 3.6 + r.uniform(-.4, .4):.1f} {y + r.uniform(-1, 1):.1f}l{r.uniform(-.8, .8):.1f} {13 + r.uniform(-.8, .8):.1f}"
        d += f"M{x - 2.4} {y + 10 + r.uniform(-1, 1):.1f}L{x + 13.4} {y + 3 + r.uniform(-1, 1):.1f}"
    return d


def marks(n, id_, label):
    """The same marks laid out twice: five hundred to a row on wide screens, two hundred to a row on phones."""
    out = ""
    for k, per in (("w", 5), ("n", 2)):
        t, rows = n // 100, -(-n // (per * 100))
        full, rest = divmod(t, per)
        area = (f'<rect width="{per * 200}" height="{full * 42}" fill="url(#{id_}{k})"/>' if full else "") + (f'<rect y="{full * 42}" width="{rest * 200}" height="42" fill="url(#{id_}{k})"/>' if rest else "")
        out += (f'<svg class="cx-marks cx-{k}" viewBox="0 0 {per * 200} {rows * 42}" role="img" aria-label="{label}"><defs><pattern id="{id_}{k}" width="200" height="42" patternUnits="userSpaceOnUse"><path d="{tile()}" fill="none" stroke="#24338A" stroke-width="1.5" stroke-linecap="round"/></pattern></defs>{area}</svg>')
    return out


def few(n):
    d = "".join(f"M{6 + (i % 5) * 7 + (i // 5) * 44} 4l{(i % 3) - 1} 26" for i in range(n) if i % 5 != 4) + "".join(f"M{1 + (i // 5) * 44} 24l32-13" for i in range(n) if i % 5 == 4)
    return f'<svg viewBox="0 0 80 34" aria-hidden="true"><path d="{d}" fill="none" stroke="#CC1B2D" stroke-width="2.6" stroke-linecap="round"/></svg>'


def destiny(C, back):
    CT = C["contact"]
    values = ["Integrity", "Excellence", "Service", "Accountability", "Teamwork", "Respect for one another", "People participation and local ownership", "The Great Commission"]
    subjects = [("Faith", "Spiritual growth and discipleship", ["Camps", "Vacation Bible School", "A Bible of their own", "Bible trivia"]),
                ("Learning", "Education", ["Entry level", "Primary and secondary", "College", "University"]),
                ("Health", "Body and wellbeing", ["Hospital bills", "Health screenings", "Health talks"]),
                ("Talent", "Gifts worth training", ["Football", "Music", "Drama", "Computers", "Volleyball", "Athletics"])]
    rows = "".join(f'<li class="cxs{i}"><h3>{a}<small>{b}</small></h3><ul>{"".join(f"<li>{x}</li>" for x in xs)}</ul></li>' for i, (a, b, xs) in enumerate(subjects))
    kinds = [("financial", "Financial support"), ("education", "Education"), ("health", "Health"), ("materials", "Learning materials"), ("talent", "Coaching or talent"), ("partner", "Partnership"), ("other", "Something else")]
    fields = f"""<div class="sv-two">{field("s-name", "name", "Full name", req=1, auto="name", mx=100)}{field("s-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("s-email", "email", "Email", auto="email", typ="email", mx=120)}{select("s-kind", "support", "How you would like to help", kinds)}</div>
 {field("s-msg", "message", "Your message", req=1, mx=800, area=3, hint="Please do not include a child’s name, school or photograph.")}
 {consent("s-ok", "The church office may keep these details and contact me.")}
 <p class="sv-priv">Kept privately for the church office. <a href="privacy.html">Privacy</a></p>"""
    pay = lambda k, v: f'<div><dt>{k}</dt><dd><b>{v}</b><button type="button" data-copy="{v}" hidden>Copy<span class="sr-only"> {k.lower()} {v}</span></button></dd></div>'
    return f"""<div class="sv up up-cd">
<section class="cx-cover" aria-labelledby="h"><div class="cx-book"><h1 id="h">Child of Destiny</h1>
 <p class="cx-line">Two hundred children, three workers and a church that said yes.</p>
 <dl class="cx-label"><div><dt>Started</dt><dd>December 2003</dd></div><div><dt>Church</dt><dd>LCC Nakuru</dd></div><div><dt>Subject</dt><dd>The whole child</dd></div></dl>
 <a class="cx-help" href="#support">Support a child’s future</a></div></section>
<section class="cx-page" aria-labelledby="c"><h2 id="c">One mark for every child</h2>
 <p class="cx-in">Child of Destiny began under LCC’s We Care Programme, in partnership with Compassion International Kenya. This is how the register filled.</p>
 <ol class="cx-count">
 <li><p><b>200</b> children in the first intake, December 2003</p>{marks(200, "m2", "Two hundred pen marks, one for each child in the first intake")}<ul class="cx-few"><li>{few(3)}three workers</li><li>{few(7)}seven on the management team</li></ul></li>
 <li><p><b>500</b> and more children served directly as the project grew</p>{marks(500, "m5", "Five hundred pen marks")}</li>
 <li><p><b>2,500</b> and more people reached, once caregivers, brothers and sisters are counted</p>{marks(2500, "m25", "Two thousand five hundred pen marks")}</li></ol>
 <p class="cx-src">Figures from the church’s own account of the programme since 2003.</p></section>
<section class="cx-verse" aria-label="Jeremiah 1:5"><blockquote><p>Before I formed thee in the belly <span class="cx-mk">I knew thee<svg viewBox="0 0 600 40" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M6 26C120 12 300 8 594 18M40 35C200 24 380 22 560 30"/></svg></span>; and before thou camest forth out of the womb I sanctified thee, and I ordained thee a prophet unto the nations.</p><cite>Jeremiah 1:5, KJV</cite></blockquote></section>
<section class="cx-why" aria-labelledby="w"><h2 id="w">What we are raising them for</h2><p class="cx-vision">To be the leading center of modeling holistic development of children and youth to the glory of God.</p>
 <div class="cx-miss"><h3>Our mission</h3><p>To nurture, reconcile and equip less fortunate children, give them hope, develop their lives holistically, and release them into the community as resourceful and fulfilled Christian adults, to the glory of God.</p></div>
 <div class="cx-val"><h3>What we hold to</h3><ul>{"".join(f"<li>{v}</li>" for v in values)}</ul></div></section>
<section class="cx-table" aria-labelledby="t"><h2 id="t">The timetable</h2><p>Four subjects. No child takes only one.</p><ol>{rows}</ol></section>
<section class="cx-years"><figure>{img("w-one", "The LCC congregation standing together in the sanctuary, seen from above", "100vw", pos="50% 40%")}<figcaption>The congregation at LCC Nakuru</figcaption></figure><div><p><b>Over KSh 200 million</b> invested in children across the life of the programme, by the church’s account.</p></div></section>
<section class="cx-back" aria-labelledby="b"><h2 id="b">They come back</h2><div><p class="dq-lead">Young adults who grew up in the project still gather in Nakuru. They have held a homecoming at the church and gone out together to serve other people.</p>
 <ul><li><a href="https://www.youtube.com/watch?v=7dB3TQ5fYdY" rel="noopener" target="_blank"><b>The 2024 homecoming</b><span>Former students’ film, YouTube</span></a></li><li><a href="https://www.youtube.com/watch?v=4BerLoBzask" rel="noopener" target="_blank"><b>A day with the elderly at Makuti</b><span>Former students’ film, YouTube</span></a></li></ul></div></section>
<section class="cx-give" id="support" aria-labelledby="g"><div class="cx-slip"><h2 id="g">Help nurture a child’s future</h2><p>Gifts for children go through LCC WeCare Welfare by M‑Pesa.</p>
 <dl>{pay("Business number", WELFARE[0])}{pay("Account number", WELFARE[1])}</dl>
 <ol><li>Open M‑Pesa and choose Lipa na M‑Pesa, then Pay Bill.</li><li>Enter the business number and the account number above.</li><li>Enter the amount. Check the name M‑Pesa shows before you enter your PIN.</li></ol>
 <p class="cx-note">For welfare only. Tithes and offerings are on the <a href="give.html">Give page</a>. Questions? Call <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p><p class="sr-only" role="status" data-copied></p></div>
 <div class="cx-ask"><h2 id="q">Help another way</h2><p>School materials, a health talk, coaching, a partnership. Tell us and the office will call you.</p>{form("support", "q", fields, "Send to the church office")}</div></section>
<section class="cx-safe"><p><b>Children come first.</b> A child’s name, face and story belong to them, so you will not find them here. Anyone who serves with children meets the church first.</p></section>
{back("child-of-destiny.html")}
</div>"""


# ---------------------------------------------------------------- Community Outreach: an uneven spread, one programme each
def outreach(C, house, offer, offer_dialog):
    CT = C["contact"]
    return f"""<div class="sv sv-out up up-co">
<section class="ot-hero" aria-labelledby="ot-h"><div class="ot-up">{img("o-raise", "A woman lifts both hands in worship, facing the cross at LCC", "(max-width:760px) 40vw, 25vw", eager=True, pos="50% 0")}</div><p class="ot-a">Community Outreach at Life Celebration Centre</p><div class="ot-across">{img("d-welcome", "Two women greet each other with a handshake and a smile outside the church", "100vw", eager=True, pos="50% 16%")}</div>
 <h1 id="ot-h"><span>Love God.</span> <span>Love People.</span></h1>
 <p class="ot-b">Faith comes alive when love moves beyond words, through compassion, generosity and practical care for the people around us.</p></section>
<section class="oy" aria-labelledby="oy-h"><h2 id="oy-h">Four ways the church leaves the building</h2>
 <article class="oy-care"><a href="care-ministry.html">{img("o-pray", "People stand with heads bowed as a pastor prays with his hand on a man’s shoulder", "(max-width:760px) 100vw, 58vw", pos="50% 35%")}<h3>Care Ministry</h3></a><p>Someone who comes, and comes again. Prayer, company and practical help in a hard season.</p></article>
 <article class="oy-dest"><a href="child-of-destiny.html"><h3>Child of Destiny</h3><p>Faith, learning, health and talent for children from low-income homes.</p><span>Started <i>December 2003</i></span></a></article>
 <article class="oy-store"><a href="tabitha-cornelius-store.html">{house(k="l")}<h3>The Tabitha and Cornelius Store</h3></a><p>Food, clothing and useful things, given by some and received by others with dignity.</p></article>
</section>
<section class="oy-reh" aria-labelledby="oy-r"><svg viewBox="0 0 1440 520" preserveAspectRatio="none" aria-hidden="true"><path d="M0 520V470H240V400H480V320H720V230H960V130H1200V0H1440V520Z" fill="#060555"/></svg><span class="oy-hold"><img src="assets/img/serve/r-hands-1500.webp" srcset="assets/img/serve/r-hands-800.webp 800w, assets/img/serve/r-hands-1500.webp 1500w" sizes="69vw" width="1500" height="1000" alt="A younger hand holding an older hand" loading="lazy" decoding="async"></span><div><h2 id="oy-r"><a href="rehabilitation-programme.html">Every life deserves another beginning</a></h2><p>The Alcoholic Anonymous Rehabilitation Programme: support to recover, and business training to rebuild.</p></div></section>
<section class="oy-end" aria-labelledby="ot-j">{img("d-street", "LCC volunteers in high-visibility vests walk through a Nakuru street during an outreach", "100vw", pos="50% 30%")}<div><h2 id="ot-j">Love needs hands</h2><p>Time, a skill, a listening ear. Tell us what you can offer.</p><p class="sv-act">{offer("any", "Offer to help")}<a class="oy-call" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
{offer_dialog(CT)}
</div>"""


# ---------------------------------------------------------------- Books & Publications: covers on a table, then an index
def cover(b, sizes, eager=False, alt=""):
    s = f"assets/img/books/{b['slug']}"
    return f'<img src="{s}-760.webp" srcset="{s}-320.webp 320w, {s}-760.webp 760w" sizes="{sizes}" width="760" height="1075" alt="{e(alt)}" {"" if eager else "loading=lazy "}decoding="async">'


def books(C):
    CT, L = C["contact"], BOOKS["books"]
    order = {"bridge-evangelism-initiative": "a", "living-in-the-light-of-eternity": "b", "discipleship-manual": "c", "understanding-salvation": "d", "hard-pressed-but-not-crushed": "e", "spiritual-father-son-relationship": "f", "laws-that-govern-success": "g", "congregational-responsibility": "h"}
    table = "".join(f'<li class="t{order[b["slug"]]}"><a href="#{b["slug"]}" aria-label="{e(b["title"])}">{cover(b, "(max-width:760px) 40vw, 22vw", True)}</a></li>' for b in L)
    items = ""
    for b in L:
        sub = f'<p class="bx-sub">{e(b["subtitle"])}</p>' if b["subtitle"] else ""
        rec = f'<p class="bx-rec">{e(b["record"])}</p>' if b["record"] else ""
        items += (f'<li id="{b["slug"]}" style="--g:{b["ground"]}"><h3><button type="button" aria-expanded="true" aria-controls="p-{b["slug"]}">{e(b["title"])}</button></h3>'
                  f'<div class="bx-p" id="p-{b["slug"]}"><figure>{cover(b, "(max-width:760px) 60vw, 28vw", alt="Front cover of " + b["title"])}</figure><div>{sub}<p>{e(b["text"])}</p>{rec}<p class="bx-av">Available through the church. <a href="#enquire" data-book="{b["slug"]}">Enquire about this book</a></p></div></div></li>')
    pubs = "".join(f'<li><a href="{e(p["link"])}"><img src="{p["cover"]}-420.webp" width="420" height="{round(420 / (.471 if "wecare" in p["cover"] else .7071))}" alt="" loading="lazy" decoding="async"><b>{e(p["title"])}</b><span>{e(p["kind"])}</span></a></li>' for p in C["publications"] if p.get("published"))
    fields = f"""{select("k-book", "book", "Which book", [(b["slug"], b["title"]) for b in L] + [("other", "Another title")])}<div class="sv-two">{field("k-name", "name", "Full name", req=1, auto="name", mx=100)}{field("k-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}</div>
 {field("k-email", "email", "Email", auto="email", typ="email", mx=120)}{field("k-msg", "message", "Message", mx=800, area=2)}
 {consent("k-ok", "The church office may keep these details and contact me about this book.")}
 <p class="sv-priv">This is an enquiry, not an order. <a href="privacy.html">Privacy</a></p>"""
    return f"""<div class="sv up up-bk">
<section class="bx-table" aria-labelledby="h"><h1 id="h">Books &amp; Publications</h1><p>Eight books by Rev. Elijah Mwangi, written for the people he pastors.</p><ul>{table}</ul></section>
<section class="bx-index" aria-labelledby="i"><h2 id="i" class="sr-only">The books</h2><ol data-books>{items}</ol></section>
<section class="bx-by" aria-labelledby="y"><figure>{img("../leaders/elijah-mwangi", "Rev. Elijah Mwangi", "(max-width:760px) 60vw, 26vw") if False else '<img src="assets/img/leaders/elijah-mwangi-840.webp" srcset="assets/img/leaders/elijah-mwangi-420.webp 420w, assets/img/leaders/elijah-mwangi-840.webp 840w" sizes="(max-width:760px) 70vw, 30vw" alt="Rev. Elijah Mwangi" loading="lazy" decoding="async">'}</figure>
 <div><h2 id="y">The author is usually at the front of the room</h2><p>Rev. Elijah Mwangi is Lead Pastor of Life Celebration Centre and convener of the Cutting Edge Conference. He holds a master’s degree in theology from Beacon University College of Ministry.</p><p>His messages are free to hear in the <a href="sermons.html">sermon library</a>.</p></div></section>
<section class="bx-ask" id="enquire" aria-labelledby="a"><div><h2 id="a">Ask for a copy</h2><p>Tell us which book you would like. The church office will call to say whether it is in and how to collect it.</p><p>Or ask at the office on Kariba Road, <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p></div>{form("book", "a", fields, "Send my enquiry")}</section>
<section class="bx-more"><div><h2>From our Presiding Bishop</h2><p><cite>The Father’s Heart: Raising Sons, Shaping Destinies, and Building Generations</cite> by Bishop Dr. Mark Kariuki, who founded this church. It is sold by its publisher, not by LCC.</p><a class="sv-go" href="https://www.urbanpress.us/product-page/the-father-s-heart-raising-sons-shaping-destinies-and-building-generations" rel="noopener" target="_blank">See it at Urban Press {GO}</a></div>
 <div><h2>Church brochures</h2><ul>{pubs}</ul></div></section>
</div>"""


# ---------------------------------------------------------------- events.html: the 2027 calendar, and the men's record
def span(a, b):
    a, b = D(a), D(b)
    if a == b:
        return f"{a.day}", f"{a:%B}"
    if a.month == b.month:
        return f"{a.day}–{b.day}", f"{a:%B}"
    return f"{a.day}–{b.day}", f"{a:%B} to {b:%B}"


def year():
    y0 = datetime.date(YEAR["year"], 1, 1)
    x = lambda d: (d - y0).days / 365 * 1200
    grid = "".join(f'<path d="M{x(datetime.date(YEAR["year"], m, 1)):.1f} 0V74"/>' for m in range(1, 13))
    names = "".join(f'<text x="{x(datetime.date(YEAR["year"], m, 1)) + 7:.1f}" y="16">{datetime.date(YEAR["year"], m, 1):%b}</text>' for m in range(1, 13))
    bars = "".join(f'<rect x="{x(D(v["start"])):.1f}" y="{28 if v["at_lcc"] else 46}" width="{max(5, x(D(v["end"])) - x(D(v["start"])) + 3.3):.1f}" height="{46 if v["at_lcc"] else 28}" fill="{"#CC1B2D" if v["at_lcc"] else "#24338A"}"/>' for v in YEAR["events"])
    rows = ""
    for v in YEAR["events"]:
        d, m = span(v["start"], v["end"])
        t = e(v["title"])
        if "Cutting Edge" in v["title"]:
            t = f'<a href="#conference">{t}</a>'
        note = f'<small>{e(v["note"])}</small>' if v["note"] else ""
        rows += f'<li class="{"at" if v["at_lcc"] else ""}" data-until="{v["end"]}"><time datetime="{v["start"]}"><b>{d}</b> {m}</time><h3>{t}{note}</h3><p>{e(v["place"])}</p></li>'
    return f"""<section class="up yr" id="calendar" aria-labelledby="cal-h"><div class="yr-top"><h2 id="cal-h">{YEAR["year"]} across Deliverance Church</h2><p>National gatherings and LCC’s own dates, from the church calendar. <b>Red</b> is hosted here at LCC Nakuru.</p></div>
 <svg class="yr-strip" viewBox="0 0 1200 74" aria-hidden="true"><g stroke="#11142E" stroke-opacity=".28">{grid}</g><g>{names}</g>{bars}</svg>
 <ol>{rows}</ol><p class="yr-foot">Dates can change. Venues are added as the national office announces them.</p></section>"""


def men():
    i = "assets/img/events/"
    return f"""<section class="up mn" id="men" aria-labelledby="mn-h"><figure class="mn-a"><img src="{i}poster-men-arise-886.webp" srcset="{i}poster-men-arise-480.webp 480w, {i}poster-men-arise-886.webp 886w" sizes="(max-width:760px) 88vw, 40vw" width="886" height="886" alt="Poster for Men Arise Prayer and Fellowship with Rev. Elijah Mwangi" loading="lazy" decoding="async"><figcaption>Saturday 10 October 2026</figcaption></figure>
 <div class="mn-t"><h2 id="mn-h">Sons of Faith</h2><blockquote><p>Men ought always to pray, and not to faint.</p><cite>Luke 18:1, KJV</cite></blockquote><p>In 2026 the men of LCC met at dawn for Men Arise, then spent two weeks in November preparing boys for manhood through Coming of Age.</p><p class="mn-next">Next for men: the National Eagles’ Kesha on 19 March 2027, here at LCC, and the Men’s Conference from 21 to 24 September.</p><p><a href="rites-of-passage.html">About Coming of Age</a></p></div>
 <figure class="mn-b"><img src="{i}coming-of-age-2026-1132.webp" srcset="{i}coming-of-age-2026-640.webp 640w, {i}coming-of-age-2026-1132.webp 1132w" sizes="(max-width:760px) 88vw, 30vw" width="1132" height="630" alt="Upper part of the Coming of Age 2026 poster: Give us a boy, we give you a man" loading="lazy" decoding="async"><figcaption>15 to 28 November 2026</figcaption></figure></section>"""
