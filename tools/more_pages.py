"""Kings Crest Academy, Truth TV, Rites of Passage, Books & Publications, and the recovery programme under Community Outreach.

Each page has its own geometry, drawn here in code. Evidence, open questions and sources: research/ministries-more/REGISTER.md.
Programmes and publications are kept in data/content.json ("truth_tv", "publications").
"""
import html
import math
from departments_page import img, field, GO
from family_pages import crumbs, ask_form, choose, consent
import outreach_pages
import support
import upgrade_pages
from kings_page import academy
from rites_live import rites  # the redesign waits in rites_page.py for consent

e = lambda s: html.escape(str(s), quote=True)
YT = "https://www.youtube.com/"
EXT = 'rel="noopener" target="_blank"'


# ---------------------------------------------------------------- Truth TV: a wall of screens
def screen(v, cls, name, sub="", hd=True):
    src = f'https://i.ytimg.com/vi/{v}/{"maxresdefault" if hd else "hqdefault"}.jpg'
    return (f'<figure class="video tv-s {cls}"><div class="frame"><img src="{src}" alt="" width="1280" height="720" loading="lazy" decoding="async"><button class="play" type="button" data-yt="{v}" aria-label="Play {e(name)}"></button></div>'
            f'<figcaption><b>{e(name)}</b>{f"<span>{e(sub)}</span>" if sub else ""}</figcaption></figure>')


def card():
    """A broadcast test card in the church's own colours."""
    col = ["#FFFFFF", "#FFC94D", "#AEBBF2", "#3A4BB0", "#EE283B", "#A31223", "#24338A"]
    bars = "".join(f'<path d="M{i * 120} 0h120v300h-120z" fill="{c}"/>' for i, c in enumerate(col))
    low = "".join(f'<path d="M{i * 120} 300h120v50h-120z" fill="{c}"/>' for i, c in enumerate(reversed(col)))
    grid = "".join(f'<path d="M{x} 350v130"/>' for x in range(0, 841, 40)) + "".join(f'<path d="M0 {y}h840"/>' for y in (350, 393, 436, 480))
    return f'<svg class="tv-card" viewBox="0 0 840 480" preserveAspectRatio="none" aria-hidden="true">{bars}{low}<path d="M0 350h840v130H0z" fill="#0B0D26"/><g stroke="#AEBBF2" stroke-opacity=".6" fill="none">{grid}</g></svg>'


def truth(C):
    P, SO = C["truth_tv"], C["social"]
    rows = ""
    for i, p in enumerate(P):
        more = f'{YT}playlist?list={p["list"]}' if p.get("list") else f'{YT}watch?v={p["video"]}'
        rows += (f'<li>{screen(p["video"], "", p["name"], hd=p["video"] != "H3CrtsKISSM")}<div><h3>{e(p["name"])}</h3><p class="tv-w">{e(p["with"])}</p><p>{e(p["line"])}</p><a class="sv-go" href="{more}" {EXT}>{"All episodes" if p.get("list") else "Watch"}<span class="sr-only"> of {e(p["name"])} on YouTube</span> {GO}</a></div></li>')
    return f"""<div class="sv sv-tv">
<section class="tv-hero" aria-labelledby="h"><div class="tv-wall"><figure class="tv-crew">{img("g-crew", "An LCC camera operator and a colleague with a headset film an outdoor outreach", "(max-width:760px) 50vw, 32vw", eager=True, pos="40% 30%")}</figure><div class="tv-name"><h1 id="h">Truth TV</h1></div>{card()}<p class="tv-verse">“And ye shall know the truth, and the truth shall make you free.” <cite>John 8:32, KJV</cite></p><i class="tv-dot" aria-hidden="true"></i></div></section>
<section class="tv-say"><h2>One message. Every screen in the house.</h2><div><p class="dq-lead">Truth TV shares God’s grace through broadcast media. Its mission is to make the truth of the cross known.</p><p class="sv-act"><a class="btn btn-sun" href="{YT}channel/UCjGiHZ6e-NK0b-oPTzij70g" {EXT}>Watch on YouTube</a><a class="sv-go" href="https://live.lcc.germaineinstitute.ac.ke/">Sunday services from LCC {GO}</a></p></div></section>
<section class="tv-prog" aria-labelledby="p"><h2 id="p">Programmes to watch</h2><ul>{rows}</ul></section>
<section class="tv-out" aria-labelledby="o"><h2 id="o">Stay tuned in</h2><ul><li><a href="{YT}channel/UCjGiHZ6e-NK0b-oPTzij70g" {EXT}>YouTube <span>Truth TV Kenya</span></a></li><li><a href="https://www.facebook.com/truthtvkenya" {EXT}>Facebook <span>truthtvkenya</span></a></li><li><a href="https://www.instagram.com/truthtvkenya/" {EXT}>Instagram <span>@truthtvkenya</span></a></li><li><a href="tel:+254722487121">Call Truth TV <span>0722 487 121</span></a></li></ul>
<div><p class="dq-lead">Church members and friends keep Truth TV on air.</p><p>To support the station, share a story or ask about a programme, call the Truth TV number or <a href="contact.html#message">write to the church</a>.</p></div></section>
</div>"""


# ---------------------------------------------------------------- Books & Publications: a printer's grid
def sheet():
    """An imposition sheet: columns, margins, register marks and one open book."""
    col = "".join(f'<path d="M{60 + i * 110} 0V760"/>' for i in range(13))
    row = "".join(f'<path d="M0 {y}H1440"/>' for y in (60, 280, 500, 720))
    reg = "".join(f'<g transform="translate({x} {y})"><circle r="13"/><path d="M-22 0h44M0-22v44"/></g>' for x, y in ((60, 60), (1380, 60), (60, 720), (1380, 720), (720, 60)))
    return f"""<svg class="bk-sheet" viewBox="0 0 1440 760" preserveAspectRatio="xMaxYMid slice" aria-hidden="true"><g fill="none" stroke="#24338A" stroke-opacity=".22">{col}{row}</g><g class="reg" fill="none" stroke="#CC1B2D" stroke-width="2">{reg}</g>
 <g transform="translate(236 0)"><path d="M940 700C900 640 810 612 720 620V330c100-10 180 20 220 80z" fill="#060555"/><path d="M940 700c40-60 130-88 220-80V330c-100-10-180 20-220 80z" fill="#24338A"/><path d="M940 700V410c30-70 110-120 210-130v300c-90 6-170 50-210 120z" fill="#CC1B2D"/><path d="M940 700V410c-10-90 40-180 130-220v290c-80 40-120 130-130 220z" fill="#FFC94D"/><path d="M940 700V410C900 330 900 220 950 140v290c-30 80-30 180-10 270z" fill="#AEBBF2"/></g></svg>"""


def books(C):
    CT = C["contact"]
    li = ""
    for p in C["publications"]:
        if not p.get("published"):
            continue
        c = p["cover"]
        r = .471 if "wecare" in c else .7071
        by = f'<p class="bk-by">{e(p["author"])}</p>' if p.get("author") else ""
        li += (f'<li><figure><img src="{c}-840.webp" srcset="{c}-420.webp 420w, {c}-840.webp 840w" sizes="(max-width:760px) 56vw, 26vw" width="840" height="{round(840 / r)}" alt="Cover of the printed {e(p["kind"].lower())}: {e(p["title"])}" loading="lazy" decoding="async"></figure>'
               f'<div><p class="bk-kind">{e(p["kind"])}</p><h3>{e(p["title"])}</h3>{by}<p>{e(p["text"])}</p><a class="sv-go" href="{e(p["link"])}">{e(p["link_text"])} {GO}</a></div></li>')
    return f"""<div class="sv sv-bk">
<section class="bk-hero" aria-labelledby="h">{sheet()}<h1 id="h"><span>Books</span> <span class="amp">&amp;</span> <span>Publications</span></h1><p class="dq-lead">Words from this house that you can hold, keep and pass on.</p></section>
<section class="bk-verse" data-in><p>Write the vision, and make it plain upon tables, that he may run that readeth it.</p><cite>Habakkuk 2:2, KJV</cite></section>
<section class="bk-list" aria-labelledby="l"><h2 id="l">In print</h2><ul>{li}</ul><p class="bk-copy">For a printed copy, ask at the church office on Kariba Road or call <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p></section>
<section class="bk-read" aria-labelledby="r"><h2 id="r">Something to read, <em>something to hear</em></h2><ul><li><h3>Sermon notes</h3><p>Outlines from Rev. Elijah Mwangi’s teaching, with the scriptures to look up, are shared on the church’s Facebook page.</p><a class="sv-go" href="{e(C['social']['facebook'])}" {EXT}>Read on Facebook {GO}</a></li><li><h3>The messages</h3><p>Hear the full teaching, from recent Sundays and from the Cutting Edge Conference.</p><a class="sv-go" href="sermons.html">Listen to sermons {GO}</a></li><li><h3>Church stories</h3><p>What God has done, told by the people it happened to.</p><a class="sv-go" href="testimonies.html">Read testimonies {GO}</a></li></ul></section>
<section class="bk-ask" id="ask" aria-labelledby="a"><div><h2 id="a">Looking for a title?</h2><p>Tell us what you would like to read, or ask about something you heard in a service.</p></div>{ask_form(["books"], "a", "Send my request", ("self", "other"), msg="What are you looking for?")}</section>
</div>"""


# ---------------------------------------------------------------- recovery: scattered pieces become a path
def rebuild():
    """Loose triangles on the left settle into a rising stair and, at the top, one whole circle."""
    loose = [(90, 690, 58, 20, "#3A4BB0"), (200, 800, 46, 75, "#CC1B2D"), (250, 660, 44, 140, "#AEBBF2"), (345, 760, 56, 200, "#FFC94D"), (90, 830, 32, 40, "#AEBBF2"), (380, 640, 26, 100, "#3A4BB0"), (450, 830, 44, 10, "#CC1B2D"), (470, 690, 34, 160, "#AEBBF2")]
    t = "".join(f'<path class="rh-l" style="--i:{i}" d="M0 {-s}L{s * .9:.0f} {s * .6:.0f}L{-s * .9:.0f} {s * .6:.0f}z" transform="translate({x} {y}) rotate({r})" fill="{c}"/>' for i, (x, y, s, r, c) in enumerate(loose))
    st = ""
    for i, (a, b) in enumerate((("#24338A", "#3A4BB0"), ("#3A4BB0", "#AEBBF2"), ("#A31223", "#CC1B2D"), ("#CC1B2D", "#FF6A3D"), ("#E9A23B", "#FFC94D"))):
        x, y = 540 + i * 170, 700 - i * 92
        st += f'<path d="M{x} {y}h170V900h-170z" fill="{a}"/><path d="M{x} {y}h170L{x} {y + 170}z" fill="{b}"/>'
    return f'<svg class="rh-art" viewBox="0 0 1440 900" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">{t}{st}<circle cx="1305" cy="190" r="104" fill="#FFE9BF"/><path d="M1305 86a104 104 0 0 1 0 208z" fill="#FFC94D"/></svg>'


NAME = "Alcoholic Anonymous Rehabilitation Programme"
INTEREST = [("rehab", "Rehabilitation support"), ("business", "Business training"), ("skills", "Skills development"), ("general", "General programme enquiry"), ("other", "Other")]


def recovery(C):
    CT = C["contact"]
    way = [("Welcome", "Come as you are, even if this is the third time you have tried. Somebody will sit with you."), ("A meal and God’s word", "Food is shared first. Then simple teaching, with time to ask."), ("Someone who listens", "Together as a group, and one to one."), ("Skill and work", "Training that helps you earn, plan and run something of your own."), ("Home again", "Family, church and neighbourhood, one mended relationship at a time.")]
    pts = [(70, 60), (330, 150), (610, 70), (890, 170), (1180, 60)]
    line = "M70 60" + "".join(f"C{x0 + 130} {y0} {x1 - 130} {y1} {x1} {y1}" for (x0, y0), (x1, y1) in zip(pts, pts[1:]))
    dots = "".join(f'<path d="M{x - 26} {y}l26-26 26 26-26 26z" fill="{c}"/>' for (x, y), c in zip(pts, ("#24338A", "#3A4BB0", "#CC1B2D", "#E9A23B", "#060555")))
    return f"""<div class="sv sv-rh">
<section class="rh-hero" aria-labelledby="h">{rebuild()}<div><p class="dq-k">{NAME}</p><h1 id="h">Every life deserves another <em>beginning</em></h1><p class="sv-act"><a class="btn btn-sun" href="#ask">Ask for help</a><a class="sv-go" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
<section class="rh-about"><h2>Restoring hope. Rebuilding purpose.</h2><div><p class="dq-lead">This is LCC’s outreach to people whose lives have been affected by alcohol and drug abuse. It brings together rehabilitation support, training and the friendship of a church.</p><p>It grew out of the Thursday class, a mentorship and rehabilitation class begun by Pastor Mary. In November 2025 the church stood and celebrated with people who had come through it.</p></div></section>
<section class="rh-way" aria-labelledby="w" data-in><h2 id="w">How we walk together</h2><svg viewBox="0 0 1250 230" preserveAspectRatio="none" aria-hidden="true"><path class="ln" pathLength="1" d="{line}" fill="none" stroke="#24338A" stroke-width="5"/>{dots}</svg><ol>{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in way)}</ol><p class="dq-small">People move at their own pace, and often in their own order.</p></section>
<section class="rh-work" aria-labelledby="b"><div class="rh-steps with">{support.pic("r-sew", 700, 1400, 1600, 1067, "Hands guide white cloth under the needle of a sewing machine", "(max-width:760px) 100vw, 42vw")}</div><div class="rh-wt"><h2 id="b">Something to get up for</h2><p class="dq-lead">Leaving a habit makes a space. Work, skill and purpose help to fill it.</p><dl><div><dt>Business training</dt><dd>Support for people who want to start a small business, or make one stronger.</dd></div><div><dt>Skills and empowerment</dt><dd>Training that helps a person find what they are good at, and use it.</dd></div></dl><p>We cannot promise a job, or make the road easy. We can walk some of it with you.</p></div></section>
<section class="rh-care"><figure>{img("o-cups", "Two cups of tea on a blue table, a hand resting beside one of them", "(max-width:760px) 100vw, 50vw")}</figure><div><h2>What this is, and what it is not</h2><p>This is church-based support: mentorship, teaching, prayer and training. It is not a clinic. For withdrawal, illness or danger, please go to a hospital straight away.</p><p>The programme belongs to Life Celebration Centre. It is not run by the worldwide fellowship called Alcoholics Anonymous.</p><h3>If you love someone who is struggling</h3><p>You can call for them, or come with them. We ask our church to welcome people without suspicion.</p></div></section>
<section class="rh-ask" id="ask" aria-labelledby="a"><div class="rh-at"><h2 id="a">Take the first step</h2><p class="dq-lead">Tell us how to reach you. That is enough for today.</p><p>This form is an expression of interest. It does not admit you to the programme. A person from the church will call to talk about what comes next.</p><p>Would you rather speak now? <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p></div>
 <div class="fx-form"><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate aria-labelledby="a"><input type="hidden" name="type" value="recovery"><div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <div class="sv-two">{field("r-name", "name", "Full name", req=1, auto="name", mx=100)}{field("r-pref", "preferred", "Name you like to be called", auto="nickname", mx=60)}{field("r-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("r-email", "email", "Email", auto="email", typ="email", mx=120)}{field("r-place", "place", "Area or town", req=1, mx=80)}{choose("r-by", "contact_by", "Best way to reach you", [("call", "Phone call"), ("sms", "Text message"), ("whatsapp", "WhatsApp"), ("email", "Email")])}{choose("r-int", "interest", "I am interested in", INTEREST)}{field("r-when", "availability", "A good time to call", mx=100)}</div>
  {field("r-msg", "message", "A short message", req=1, mx=600, area=3, hint="Please do not write about medical or drug history here. You can share that in person, if you want to.")}
  {consent("r-ok", "The church office may keep these details and contact me about the programme.")}
  <p class="sv-priv">Only authorised church staff can read this. <a href="privacy.html">Privacy</a></p><p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>Ask someone to call me</span></button></form>
  <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p></div></div></section>
<section class="dq-join" aria-labelledby="j"><h2 id="j">You can help carry this</h2><div><p>People starting again need a meal, clothes, a trade and sometimes a job. Please offer help through the church, so that it reaches everyone fairly.</p><p class="sv-act">{outreach_pages.offer("thursday", "Offer to help")}<a class="sv-go" href="tabitha-cornelius-store.html">Give clothing or food {GO}</a><a class="sv-go" href="#support">Give by M-Pesa</a></p></div></section>
{support.recovery()}
{outreach_pages.back("rehabilitation-programme.html")}
{outreach_pages.offer_dialog(CT)}
</div>"""


def pages(C):
    return [("kings-crest-academy.html", "Kings Crest Academy", "Kings Crest Academy, the school of Deliverance Church Nakuru. Ask about classes, joining, fees, transport and visiting.", academy(C)),
            ("truth-tv.html", "Truth TV", "Truth TV from Nakuru: Morning Uplift, Turning Point, Marriage Unscripted, Woman of Faith and more. Make the truth of the cross known.", truth(C)),
            ("rites-of-passage.html", "Rites of Passage", "Coming of Age, the rite of passage programme at LCC Nakuru, prepares boys for the responsibilities of manhood.", rites(C)),
            ("books-and-publications.html", "Books & Publications", "Books by Rev. Elijah Mwangi and publications from Life Celebration Centre, Nakuru. Ask the church for a copy.", upgrade_pages.books(C)),
            ("rehabilitation-programme.html", NAME, "Rehabilitation support, business training and empowerment at LCC Nakuru for people affected by alcohol and drug abuse.", recovery(C))]
