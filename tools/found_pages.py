"""Our story, our mission and the people who lead: values, history, the four components, milestones, the emblem verse
(home) and the whole leadership page. Styles: tools/found.src.css, compiled by css() into assets/css/found.css.
Behaviour: assets/js/found.js. Everything is readable without JavaScript. Record: research/story-footer/."""
import html, pathlib, re

e = lambda s: html.escape(str(s), quote=True)
ROOT = pathlib.Path(__file__).resolve().parent.parent
S, X, V, L = "assets/img/serve/", "assets/img/six/", "assets/img/events/", "assets/img/leaders/"
GO = '<svg class="fd-go" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
NEW = 'rel="noopener" target="_blank"'
TAB = '<span class="sr-only"> (opens in a new tab)</span>'


def css():
    """[N] means N design units at 1440px (or 390px on a phone). [min,N] never falls below min pixels."""
    s = (ROOT / "tools/found.src.css").read_text(encoding="utf-8")
    s = re.sub(r"\[([\d.]+),([\d.]+)\]", r"max(\1px,calc(\2*var(--u)))", s)
    s = re.sub(r"\[(-?[\d.]+)\]", r"calc(\1*var(--u))", s)
    (ROOT / "assets/css/found.css").write_text(s, encoding="utf-8", newline="\n")
    home_css(s)


def home_css(s):
    """The homepage keeps its own original type (site.css). It takes from found.css only the header, the phone text sizes and the footer."""
    part = lambda a, b: s[s.index(a):s.index(b)]
    footer = lambda block: "\n".join(r for r in re.findall(r"[^{}\n]+\{[^{}]*\}", block) if ".fz" in r.split("{")[0])
    media = lambda head, block: head + "{\n" + footer(block) + "\n}\n"
    typ = part("/* ================ 1.", "/* ================ 2.")
    phone = typ[typ.index("/* nothing below 12px"):]
    out = ("/* Homepage: header, phone text sizes and footer. Generated from tools/found.src.css by tools/found_pages.py; do not edit. */\n"
           ":root{--gold:#FFC94D}\n.brand small,.site-header .brand small{font-size:13px;font-weight:500;letter-spacing:0;text-transform:none}\n"
           ".nav a{font-size:15.5px}.nav .btn{font-size:16px;letter-spacing:-.005em}\n@media(max-width:760px){.brand small{font-size:12.5px}}\n"
           + phone + "@media(max-width:760px){.countdown small{letter-spacing:0;text-transform:none}.home-news .btn{white-space:nowrap;width:max-content;min-width:max-content}}@media(max-width:359px){.countdown{gap:7px}.countdown small{font-size:10.5px!important}}\n"
           "h1,h2,h3{text-wrap:balance}.fz p,.fz li,.fz address{text-wrap:pretty}.fz .btn{font-size:16px;letter-spacing:-.005em}\n"
           + footer(part("/* ================ 2.", "/* ================ 3.")) + "\n"
           + footer(part("/* ================ 9.", "/* very wide")) + "\n"
           + media("@media(min-width:761px) and (max-width:1080px)", part("/* ================ 10.", "/* ================ 11.").split("{", 1)[1])
           + media("@media(max-width:760px)", s[s.index("/* ================ 11."):].split("{", 1)[1].split("@media", 1)[0]))
    (ROOT / "assets/css/home.css").write_text(out, encoding="utf-8", newline="\n")


def pic(stem, a, b, w, h, alt, sizes, pos="", cls="", lazy=True):
    st = f' style="object-position:{pos}"' if pos else ""
    big = pathlib.Path(__file__).resolve().parent.parent / f"{stem}-{b}.webp"
    if big.exists():  # the real size always wins over the numbers typed at the call
        from PIL import Image
        w, h = Image.open(big).size
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{stem}-{b}.webp" srcset="{stem}-{a}.webp {a}w, {stem}-{b}.webp {b}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{e(alt)}"{st}{" loading=lazy" if lazy else ""} decoding="async">')


# ------------------------------------------------------------------ values: one line, six signs
# The names are the church's own. The verses are chosen to stand beside them; they are not official definitions.
VALUES = [
    ("Hospitality", "Given to hospitality.", "Romans 12:13",
     "M0 130H78V66a42 42 0 0 1 84 0V130H240", "M78 130V66l36 16v66z"),
    ("Integrity", "He that walketh uprightly walketh surely.", "Proverbs 10:9",
     "M0 130H240", "M120 14V82M120 82l13 18-13 28-13-28z"),
    ("Servanthood", "By love serve one another.", "Galatians 5:13",
     "M0 130H120C88 130 68 112 66 84H174C172 112 152 130 120 130H240", "M120 22c11 15 15 21 15 29a15 15 0 0 1-30 0c0-8 4-14 15-29z"),
    ("Fellowship", "All that believed were together.", "Acts 2:44",
     "M0 130H84a30 30 0 1 1 .1 0H156a30 30 0 1 1 .1 0H240", "M120 40a30 30 0 1 1-.1 0z"),
    ("Commitment", "Commit thy way unto the LORD.", "Psalm 37:5",
     "M0 130H94C152 130 168 42 120 42S88 130 146 130H240", "M74 88a46 17 0 1 0 92 0a46 17 0 1 0-92 0"),
    ("Excellence", "Whatsoever ye do, do it heartily, as to the Lord.", "Colossians 3:23",
     "M0 130H64L112 56V130H128V38L182 130H240", "M120 14V130M106 30h28"),
]


def values(names):
    assert [v[0] for v in VALUES] == list(names), "values must match data/content.json"
    li = "".join(f'<li style="--i:{i}"><svg viewBox="0 0 240 150" aria-hidden="true"><path pathLength="1" d="{a}"/><path class="fv-r" pathLength="1" d="{b}"/></svg>'
                 f'<h3>{e(n)}</h3><p>{e(q)} <cite>{e(r)}</cite></p></li>' for i, (n, q, r, a, b) in enumerate(VALUES))
    return f"""<section class="fd fv" aria-labelledby="fv-h" data-fin>
 <h2 id="fv-h">Our <em>values</em></h2>
 <ol>{li}</ol>
</section>"""


# ------------------------------------------------------------------ history
ERAS = [("1983", "Bishop Dr. Mark Kariuki founds the church in Nakuru. The first home is the Old Town Hall."),
        ("1991", "The church buys its own land and makes its home in Freehold."),
        ("Today", "The Life Celebration family gathers on General Kariba Street: a place of growth, care and transformation, led by Rev. Elijah Mwangi.")]


def history():
    big = "".join(f'<span{" class=on" if i == 0 else ""}>{y}</span>' for i, (y, _) in enumerate(ERAS))
    li = "".join(f'<li{" class=on" if i == 0 else ""}><button type="button" aria-pressed="{"true" if i == 0 else "false"}">{y}</button><p>{e(t)}</p></li>' for i, (y, t) in enumerate(ERAS))
    return f"""<section class="fd fh" aria-labelledby="fh-h" data-fh>
 <h2 id="fh-h">It began in the <em>Old Town Hall</em></h2>
 <div class="fh-big" role="img" aria-label="The year in giant figures, filled with a photograph of the LCC congregation on Thanksgiving Sunday 2026"><div aria-hidden="true">{big}</div></div>
 <ol class="fh-eras">{li}</ol>
</section>"""


# ------------------------------------------------------------------ the four components of ministry
STAGES = [
    ("Evangelism", "reaches,", "Somebody told you. Go and tell somebody.",
     "We carry the good news of Jesus to the places where people already are: the market, the roadside, the open field. We listen first, then we speak plainly.",
     "How shall they hear without a preacher?", "Romans 10:14", "Matthew 28:19–20 · Mark 16:15 · Acts 1:8 · Romans 10:14–15",
     "Someone who believes should never have to walk alone.",
     (X + "evan-market", 760, 1500, 1500, 2224, "An LCC evangelism team member in a blue vest talks with a trader at his market stall", "50% 30%")),
    ("Discipleship", "grows,", "A raised hand is only the beginning.",
     "New faith needs company. Baptism, Scripture, prayer and patient friendship help a believer put down roots and grow to be like Christ.",
     "Rooted and built up in him, and stablished in the faith.", "Colossians 2:7", "Matthew 28:19–20 · Colossians 2:6–7 · 2 Timothy 2:2 · Ephesians 4:13–16",
     "A growing believer begins to see what God has placed in their hands.",
     (X + "edm-baptism", 480, 960, 960, 640, "A new believer is baptised in a pool at LCC while the church watches", "52% 60%")),
    ("Equipping", "prepares", "Every gift was given to be used.",
     "The church helps people find their gift, learn to handle Scripture well, and serve with both skill and character.",
     "For the perfecting of the saints, for the work of the ministry.", "Ephesians 4:12", "Ephesians 4:11–12 · 2 Timothy 3:16–17 · 1 Peter 4:10–11 · 2 Timothy 2:2",
     "What was learned inside the church is ready to be carried outside it.",
     (X + "edm-notes", 480, 960, 960, 442, "Members take notes from open Bibles during teaching", "38% 50%")),
    ("Sending", "sends.", "Church is where we are sent from.",
     "Some will go to the nations. Most will go home, to a family, a classroom, a workplace or a street. Each one goes as an ambassador of Christ.",
     "As my Father hath sent me, even so send I you.", "John 20:21", "John 20:21 · Acts 13:2–3 · Matthew 9:37–38 · Acts 1:8",
     "And there, someone hears the good news for the first time.",
     (X + "edm-truck", 800, 1900, 1900, 1160, "Missioner One, the LCC mission truck, on the road at dusk", "40% 50%")),
]


def four():
    n = len(STAGES)
    head = "A church that " + " ".join(f'{"and " if i == 3 else ""}<span data-ff-w="{i}"{" class=on" if i == 0 else ""}>{s[1]}</span>' for i, s in enumerate(STAGES))
    tabs = "".join(f'<li><button type="button" data-ff-to="{i}" aria-pressed="{"true" if i == 0 else "false"}">{s[0]}</button></li>' for i, s in enumerate(STAGES))
    li = ""
    for i, (name, _, say, text, q, ref, more, nxt, p) in enumerate(STAGES):
        to = STAGES[(i + 1) % n][0]
        li += (f'<li class="ff-ch{" on" if i == 0 else ""}" id="{name.lower()}"><figure>{pic(p[0], p[1], p[2], p[3], p[4], p[5], "(max-width: 760px) 30vw, 32vw", p[6])}</figure>'
               f'<div><h3>{name}</h3><p class="ff-say">{e(say)}</p><p>{e(text)}</p><blockquote>“{e(q)}” <cite>{ref}</cite></blockquote><p class="ff-ref">Read {e(more)}</p>'
               f'<p class="ff-next">{e(nxt)} <a href="#{to.lower()}" data-ff-to="{(i + 1) % n}">{"Back to " if i == n - 1 else "Then "}{to.lower()}{GO}</a></p></div></li>')
    return f"""<section class="fd ff" aria-labelledby="ff-h" data-ff data-fin>
 <header><h2 id="ff-h">{head}</h2><p>The four components of our ministry are one journey. Each leads to the next, and the last begins the first again in someone else.</p></header>
 <div class="ff-body">
  <div class="ff-dial"><svg viewBox="0 0 640 640" aria-hidden="true"><circle cx="320" cy="320" r="292"/><g><path d="M320 28A292 292 0 0 1 612 320"/><path d="M598 302l14 20 14-20"/></g></svg><ul aria-label="Choose a component">{tabs}</ul></div>
  <ol class="ff-list">{li}</ol>
 </div>
 <p class="ff-kjv">Scripture from the King James Version.</p>
</section>"""


# ------------------------------------------------------------------ milestones
ROAD = [("2018", [("", 0)]), ("2020 – 2022", [("", 1)]), ("2024", [("", 2)]),
        ("2025", [("", 3), ("9 to 14 September", {"title": "Rongai for Jesus", "text": "LCC joins a six-day mission in Rongai, in the market, by the roadside and on the football pitch."}), ("31 December", 4)]),
        ("2026", [("April", 5), ("November", 6)])]


def road(C):
    T, conf = C["about"]["timeline"], C["conference"]
    rows = ""
    for i, (year, items) in enumerate(ROAD):
        ev = ""
        for when, k in items:
            t = T[k] if isinstance(k, int) else k
            ev += f'<div><h4>{e(t["title"])}</h4>{f"<small>{when}</small>" if when else ""}<p>{e(t["text"].replace(" — ", ", "))}</p></div>'
        rows += f'<li style="--k:{i}"><h3>{year}</h3><div class="fy-ev">{ev}</div></li>'
    return f"""<section class="fd fy" aria-labelledby="fy-h" data-fin>
 <h2 id="fy-h">The road so far, <em>and the road ahead</em></h2>
 <ol>{rows}</ol>
 <div class="fy-next"><p class="fy-27" aria-hidden="true">2027</p><div><h3>{e(conf['name'])}</h3><p class="fy-th">{e(conf['theme'])}</p><p>{e(conf['dates'])} · Anchor scripture {e(conf['anchor'])}</p><p class="fy-a"><a class="btn btn-solid" href="conference.html">See the conference</a><a class="btn" href="{e(conf['register'])}" {NEW}>Register to attend{TAB}</a></p></div></div>
</section>"""


# ------------------------------------------------------------------ home: the verse on the emblem
WORK = [
    ("gospel", "to preach the gospel to the poor", "In the market and by the roadside", "Our evangelism teams go to where people already are, listen first, and speak of Jesus.",
     "ministries.html#evangelism", "Evangelism", (X + "evan-market", 760, 1500, 1500, 2224, "An evangelism team member talks with a trader at his stall", "50% 30%")),
    ("heal", "to heal the brokenhearted", "Beside the person who is hurting", "Care Ministry visits, prays, and brings practical help when life becomes too heavy to carry alone.",
     "care-ministry.html", "Care Ministry", (S + "o-embrace", 800, 1600, 1600, 1440, "Two women hold each other in a long embrace outside the church", "50% 40%")),
    ("free", "to preach deliverance to the captives", "A meal, a class, another beginning", "The Rehabilitation Programme walks with people whose lives have been affected by alcohol and drug abuse.",
     "rehabilitation-programme.html", "Rehabilitation Programme", (S + "o-cups", 600, 1000, 1000, 517, "Two mugs of tea on a shared table", "40% 50%")),
    ("sight", "and recovering of sight to the blind", "The Bible, opened every week", "Preaching and teaching that helps people see Jesus clearly, in the hall and online.",
     "sermons.html", "Sermons", (L + "elijah-preaching", 800, 1600, 1600, 1004, "Rev. Elijah Mwangi preaching at LCC", "62% 40%")),
    ("rest", "to set at liberty them that are bruised", "Someone to pray with you", "Bring what hurts. Send a private request, or join the church in prayer through the week.",
     "testimonies.html#prayer", "Pray with us", (S + "o-hands", 700, 1500, 1500, 1191, "A circle of people lay hands on one another in prayer", "50% 45%")),
]


def verse():
    ph = [f'<a href="#v-{k}" data-fl="{i}"{" class=on" if i == 0 else ""}>{q}</a>' for i, (k, q, *_) in enumerate(WORK)]
    text = f'“The Spirit of the Lord is upon me, because he hath anointed me {ph[0]}; he hath sent me {ph[1]}, {ph[2]}, {ph[3]}, {ph[4]}.”'
    li = "".join(f'<li id="v-{k}"{" class=on" if i == 0 else ""}><figure>{pic(p[0], p[1], p[2], p[3], p[4], p[5], "(max-width: 760px) 100vw, 44vw", p[6])}</figure><div><h3>{e(t)}</h3><p>{e(d)}</p><a class="fd-link" href="{h}">{e(n)}{GO}</a></div></li>'
                 for i, (k, _, t, d, h, n, p) in enumerate(WORK))
    return f"""<section class="fd fl" aria-labelledby="fl-h" data-fl-root>
 <div class="fl-say"><h2 id="fl-h"><img src="assets/img/brand/lcc-emblem-160.webp" width="160" height="160" alt="" loading="lazy" decoding="async"><span>The verse on our emblem is <em>our work in Nakuru</em></span></h2>
  <blockquote><p>{text}</p><cite>Luke 4:18, King James Version</cite></blockquote></div>
 <ul class="fl-work">{li}</ul>
 <p class="fl-all"><a class="btn btn-ghost-light" href="community-outreach.html">See all our community outreach</a></p>
</section>"""


# ------------------------------------------------------------------ leadership page
DEPT_NAME = {"one-accord": "One Accord Ministers"}
MINS = [
    ("eagles", "Eagles", "Men", "Men learning to wait on God and rise, for home, work and church.", (X + "eagles-two", 760, 1500, 1500, 1000, "Two men of the church talking in the courtyard", "60% 40%")),
    ("daughters-of-faith", "Daughters of Faith", "Women", "Women who open Scripture together and pray for one another by name.", (X + "women-six", 760, 1500, 1500, 1000, "Six women of the church standing arm in arm", "50% 40%")),
    ("youth-ablaze", "Youth Ablaze", "Youth", "Every Sunday, 1:00 pm – 2:30 pm. Young people bring their questions, their friends and their energy.", (X + "youth-dance", 760, 1500, 1500, 1000, "Young people dancing on the grass at a fellowship day", "60% 50%")),
    ("kingdom-kids", "Kingdom Kids", "Sunday school", "Where our youngest meet Jesus through story, song and kindness.", (X + "kids-stage", 760, 1500, 1500, 1000, "Kingdom Kids singing on the LCC stage", "50% 50%")),
    ("mission-and-discipleship", "Evangelism, Mission and Discipleship", "EDM", "We go out with the good news, then stay and teach.", (X + "evan-team", 480, 960, 960, 640, "The outreach team gathers in reflective vests before going out", "50% 50%")),
]


def _hero(P):
    g, m, h = P
    return f"""<section class="fd fm" aria-labelledby="fm-h">
 <svg class="fm-sail" viewBox="0 0 1440 700" preserveAspectRatio="xMinYMax slice" aria-hidden="true"><path class="a" d="M-60 700 404-30v730z"/><path class="b" d="M424 700V-60l400 760z"/></svg>
 <div class="fm-t"><h1 id="fm-h">Meet our <em>leadership</em></h1><p>They open the Word, pray with us and walk beside us. These are the pastors who shepherd and teach the LCC family.</p></div>
 <ul>
  <li class="fm-two"><img src="{L}elijah-mary-portrait-894.webp" srcset="{L}elijah-mary-portrait-480.webp 480w, {L}elijah-mary-portrait-894.webp 894w" sizes="(max-width: 760px) 84vw, 41vw" width="894" height="1091" alt="Rev. Elijah Mwangi seated, with Rev. Mary Maina standing behind him, her hands on his shoulders" fetchpriority="high" decoding="async">
   <p><a href="#elijah-mwangi"><b>Rev. Elijah Mwangi</b><span>Lead Pastor</span></a><a href="#mary-maina"><b>{e(m['name'])}</b><span>{e(m['duty'])}</span></a></p></li>
  <li class="fm-e"><img src="{L}eric-haga-portrait-427.webp" width="427" height="493" alt="{e(h['name'])}" decoding="async"><p><a href="#eric-haga"><b>{e(h['name'])}</b><span>Associate Pastor</span></a></p></li>
  <li class="fm-g"><img src="{L}gabriel-ngugi-portrait-409.webp" width="409" height="461" alt="{e(g['name'])}" decoding="async"><p><a href="#gabriel-ngugi"><b>{e(g['name'])}</b><span>Associate Pastor</span></a></p></li>
 </ul>
</section>"""


def _teach(P, card):
    """Three voices: tall portraits side by side; the chosen one opens onto the message. A phone gets the same three, one above another."""
    g, m, h = P
    W = {"eric-haga": (530, 636), "gabriel-ngugi": (490, 588), "mary-maina": (450, 540)}
    li = ""
    for i, p in enumerate((g, m, h)):
        a, b = p["messages"]
        w, t = W[p["slug"]]
        _, first, last = p["name"].split(" ")
        li += (f'<article class="pw-one{"" if i else " on"}" id="{p["slug"]}"><div class="pw-pic">{pic(L + p["slug"], 300, w, w, t, p["name"] + " speaking into a microphone at LCC", "(max-width: 760px) 100vw, 36vw")}</div>'
               f'<h3><button type="button" aria-expanded="{"false" if i else "true"}" aria-controls="pw-{p["slug"]}"><small>Rev.</small> <span>{e(first)}</span> <span>{e(last)}</span></button></h3>'
               f'<div class="pw-say" id="pw-{p["slug"]}"><div>{card(dict(id=a[2].split("=")[1], title=a[0], speaker=a[1]))}<p>{e(p["bio"])}</p>'
               f'<p class="pw-also"><a class="fd-link" href="{a[2]}" {NEW}>{e(a[0])} on YouTube{TAB}</a><a class="fd-link" href="{b[2]}" {NEW}>{e(b[0])}, {e(b[1])}{TAB}</a></p></div></div></article>')
    return f"""<section class="fd pw" aria-labelledby="pw-h" data-pw>
 <header><h2 id="pw-h">Preaching and <em>teaching</em></h2><p>Every Sunday somebody stands up with an open Bible. Press play and hear them for yourself.</p></header>
 <div class="pw-row">{li}</div>
 <p class="pw-guest">We are also blessed by guest ministers, among them <a href="conference.html">Rev. George Macharia</a>, who speaks at Cutting Edge Conference 2027, and <a href="event-leaders-summit-2026.html">Bishop Jimmy Kimani</a>, guest speaker at our Leaders’ Summit in November 2026.</p>
</section>"""


def _led(C):
    """One great circle for the lead pastor; the two associates stand on the line that leaves it, equal in size."""
    lead = C["leadership"][0]
    two = "".join(f'<li><a href="#{to}"><span class="hl-o"><img src="{L}{k}-portrait-{w}.webp" width="{w}" height="{h}" alt="" loading="lazy" decoding="async"></span><span><b>Rev. {n}</b><small>Associate Pastor</small>{d}</span></a></li>'
                  for k, w, h, n, d, to in (("eric-haga", 427, 493, "Eric Haga", "Departments and programmes", "departments"), ("gabriel-ngugi", 409, 461, "Gabriel Ngugi", "Home churches and clusters", "small-groups")))
    return f"""<section class="fd hl" id="elijah-mwangi" aria-labelledby="hl-h" data-fin>
 <figure>{pic(L + "elijah-preaching", 800, 1600, 1600, 1004, "Rev. Elijah Mwangi preaching beside a spray of flowers at LCC", "(max-width: 760px) 170vw, 100vw", "66% 30%")}</figure>
 <div class="hl-t"><h2 id="hl-h">How we are led</h2><h3>{e(lead['name']).replace(" Mwangi", " <span>Mwangi</span>")}</h3><p class="hl-r">{e(lead['role'])}</p>
  <div class="hl-b"><p>{e(lead['bio'])}</p><details><summary>His training and writing</summary><p>{e(lead['bio_more'])}</p></details>
  <p class="hl-a"><a class="btn btn-sun" href="sermons.html">Watch his messages</a><a class="btn btn-ghost-light" href="conference.html">Cutting Edge Conference</a></p></div></div>
 <ul class="hl-two">{two}</ul>
</section>"""


def _depts(teams):
    """The names run on as one large text; a round window shows the one you point at."""
    T = sorted((t for t in teams if t[0] != "evangelism"), key=lambda t: t[0] != "one-accord")  # the longest name opens, so no line stands alone
    a = " ".join(f'<li><a href="department-{t[0]}.html" data-dp="{i}"{"" if i else " class=on"}>{e(DEPT_NAME.get(t[0], t[1]))}</a></li>' for i, t in enumerate(T))
    w = "".join(f'<li{"" if i else " class=on"}><figure><img src="{S}{t[2]}-700.webp" alt="" style="object-position:{t[3]}" width="700" height="467" loading="lazy" decoding="async"></figure><div><p>{e(t[5])}</p><a class="fd-link" href="department-{t[0]}.html">{e(DEPT_NAME.get(t[0], t[1]))}{GO}</a></div></li>' for i, t in enumerate(T))
    return f"""<section class="fd dp" id="departments" aria-labelledby="dp-h" data-dp-root>
 <header><h2 id="dp-h">Departments and programmes</h2><p>Led by Rev. Eric Haga. These teams make a Sunday possible, and there is room in every one of them. <a class="fd-link" href="departments.html">Find where you could serve{GO}</a></p></header>
 <ul class="dp-names">{a}</ul>
 <ul class="dp-win">{w}</ul>
</section>"""


# each group hangs in a shape that says something about it: a wing, linked arms, a ring, a stage, a road
HANG = {"eagles": "wing", "daughters-of-faith": "arms", "youth-ablaze": "ring", "kingdom-kids": "stage", "mission-and-discipleship": "road"}


def _mins():
    P = {k: v for k, *_, v in MINS}
    P["youth-ablaze"] = (X + "youth-ring", 800, 1900, 1900, 1266, "Seen from above, young people hold hands in one great ring on the grass", "52% 45%")
    P["mission-and-discipleship"] = (X + "edm-truck", 800, 1900, 1900, 1160, "Missioner One, the LCC mission truck, on the road at dusk", "40% 50%")
    li = "".join(f'<li class="mx-{HANG[s]}"><a href="ministries.html#{s}"><span class="mx-p">{pic(P[s][0], P[s][1], P[s][2], P[s][3], P[s][4], P[s][5], "(max-width: 760px) 90vw, 42vw", P[s][6])}</span><b>{e(n)}</b><span class="mx-t"><small>{e(k)}</small>{e(t)}</span></a></li>' for s, n, k, t, _ in MINS)
    return f"""<section class="fd mx" id="ministries" aria-labelledby="mx-h" data-fin>
 <header><h2 id="mx-h">Ministries</h2><p>One church family, with a place for every age. Each ministry is led by the head of its section.</p></header>
 <ul>{li}</ul>
</section>"""


def _groups(when, tel):
    """A cluster of homes: three gabled windows with the lights on."""
    num = "+254" + tel.replace(" ", "")[1:]
    home = lambda f, a, b, w, h, alt, pos, sz: f'<figure>{pic(f, a, b, w, h, alt, sz, pos)}</figure>'
    return f"""<section class="fd sg" id="small-groups" aria-labelledby="sg-h" data-fin>
 <div class="sg-t"><h2 id="sg-h">Small groups <em>that know your name</em></h2><p>A home church is a few people from the same part of town who meet in a house to open the Bible, pray and look out for one another. Home churches and clusters are led by Rev. Gabriel Ngugi.</p>
  <p class="sg-w"><b>Wednesdays</b><span>{e(when)}</span><small>Bible study cells, in homes</small></p>
  <p class="sg-a"><a class="btn btn-solid" href="tel:{num}">Call {tel} to find one</a><a class="fd-link" href="home-churches.html">About home churches{GO}</a></p></div>
 <div class="sg-homes">{home(S + "o-friends", 500, 780, 780, 654, "Two women of the church share a table, a mug of tea and a notebook, and wave", "46% 40%", "(max-width: 760px) 60vw, 34vw")}{home(X + "women-table", 480, 960, 960, 563, "Women sing together around a table", "72% 50%", "(max-width: 760px) 50vw, 24vw")}{home(X + "edm-notes", 480, 960, 960, 442, "Members sit together with open Bibles and notebooks", "36% 50%", "(max-width: 760px) 50vw, 26vw")}</div>
</section>"""


def _close():
    """The open door: one photograph in the dark, and a doorway where the light is on."""
    im = lambda alt: pic(S + "o-pray", 800, 1900, 1900, 1177, alt, "(max-width: 760px) 200vw, 100vw")
    return f"""<section class="fd pc" aria-labelledby="pc-h" data-fin>
 <div class="pc-dark">{im("")}</div><div class="pc-door">{im("A woman lays her hand on a young woman’s shoulder and prays with her")}</div>
 <div class="pc-t"><h2 id="pc-h">Would you like to <em>speak with a pastor?</em></h2><p>For prayer, counsel or pastoral care, the church office will help you reach the right person.</p><p><a class="btn pc-b" href="contact.html">Contact the church office{GO}</a></p></div>
</section>"""


def leadership(C, card, teams, groups_when, tel):
    P = C["pastors"]
    return "\n".join([_hero(P), _teach(P, card), _led(C), _depts(teams), _mins(), _groups(groups_when, tel), _close()])
