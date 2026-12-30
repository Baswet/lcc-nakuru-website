"""Child of Destiny, the Community Outreach overview, Books & Publications, and the 2027 calendar and men's sections of events.html.

Facts: data/books.json, data/calendar_2027.json and the church's Child of Destiny brief of 29 December 2026.
Design record, references and concepts: design-audit/. Styles: assets/css/upgrade.css. Behaviour: assets/js/upgrade.js.
"""
import datetime
import html
import json
import pathlib
import destiny_page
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


def destiny(C, back):
    return destiny_page.render(C, back, WELFARE, select, form, consent)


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
<section class="bx-ask" id="enquire" aria-labelledby="a"><div><h2 id="a">Ask for a copy</h2><p>Tell us which book you would like. The church office will call to say whether it is in and how to collect it.</p><p>Or ask at the office on General Kariba Street, <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p></div>{form("book", "a", fields, "Send my enquiry")}</section>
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
