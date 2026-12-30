"""About: one dark journey. Hero and identity ("The Gathering"), leadership, church life, the invitation; and the family ribbon,
which also opens the Ministries page. Styles: tools/about.src.css, compiled into assets/css/about.css. Behaviour: assets/js/about.js.
Everything reads in full without JavaScript and stands still for visitors who ask for less motion. Record: research/about-dark/."""
import re
from found_pages import ROOT, S, X, L, GO, NEW, TAB, e, pic

J, P = "assets/img/loop-journey/", "assets/photos/"
LIVE = "https://live.lcc.germaineinstitute.ac.ke/"  # the online church: publish this page and that site together


def css():
    s = (ROOT / "tools/about.src.css").read_text(encoding="utf-8")
    s = re.sub(r"\[([\d.]+),([\d.]+)\]", r"max(\1px,calc(\2*var(--u)))", s)
    s = re.sub(r"\[(-?[\d.]+)\]", r"calc(\1*var(--u))", s)
    (ROOT / "assets/css/about.css").write_text(s, encoding="utf-8", newline="\n")


# name, stem, widths, where the subject stands in the photograph (0 to 1), extra scale inside the circle, alt
SCENES = [
    ("Worship", P + "worship-team-cross", (640, 1280, 1920), (.25, .47), 1, "The LCC worship team sings and dances on the stage beneath the cross"),
    ("Welcome", J + "hands", (900, 2048), (.46, .46), 1, "Two women greet each other with a handshake and a smile after church"),
    ("Praise", J + "arms", (1000, 2048), (.52, .50), 1, "A woman in a blue dress lifts both arms in worship"),
    ("Family", J + "crowd", (800, 1600), (.50, .52), 1, "The congregation stands together with hands raised"),
]


def hero(C):
    a, b = C["about"]["intro"].split(" Led by ", 1)
    figs = ""
    for i, (n, stem, ws, (x, y), z, alt) in enumerate(SCENES):
        src = ", ".join(f"{stem}-{w}.webp {w}w" for w in ws)
        # only the first photograph is fetched with the page; the rest follow once it has settled
        img = (f'<img src="{stem}-{ws[-1]}.webp" srcset="{src}" fetchpriority="high"' if not i else f'<img data-src="{stem}-{ws[-1]}.webp" data-srcset="{src}"')
        figs += f'<figure class="ah-f{" on" if not i else ""}" style="--fx:{x};--fy:{y}">{img} sizes="(max-width:760px) 190vw, 110vw" alt="{e(alt)}" width="1920" height="1280" decoding="async"></figure>'
    names = "".join(f'<li><button type="button" aria-pressed="{"false" if i else "true"}">{n}</button></li>' for i, (n, *_) in enumerate(SCENES))
    return f"""<section class="fd ah" aria-labelledby="ab-h" data-ah>
 <div class="ah-pin">
  <div class="ah-lens">{figs}</div>
  <svg class="ah-ring" viewBox="-600 -600 1200 1200" aria-hidden="true" focusable="false"><g class="ah-r1"><circle r="386"/><circle r="452"/><ellipse rx="590" ry="386" transform="rotate(-24)"/><ellipse rx="590" ry="386" transform="rotate(24)"/></g><g class="ah-hand"><path d="M0-374V-398"/><circle cy="-386" r="7"/></g></svg>
  <h1 id="ab-h"><span class="a">We’re Life</span> <span class="b">Celebration</span> <span class="c">Centre.</span></h1>
  <div class="ah-low"><div class="ah-in"><p>{e(a)}</p>
   <p class="ah-do"><a class="btn ah-go" href="#story">Discover our story</a><a class="fd-link" href="visit.html">Join us this Sunday</a></p></div>
  <ul class="ah-names" aria-label="Choose a photograph">{names}</ul></div>
  <div class="ah-id"><p class="ah-v"><span>Church of Choice.</span> <em>Transforming Nations for Christ.</em></p><p class="ah-w">Led by {e(b)}</p></div>
 </div>
</section>"""


# ------------------------------------------------------------------ leadership, in brief
LEADERS = [("Rev. Elijah Mwangi", "Lead Pastor", "elijah-mwangi"), ("Rev. Mary Maina", "Preaching and teaching", "mary-maina"),
           ("Rev. Eric Haga", "Associate Pastor", "eric-haga"), ("Rev. Gabriel Ngugi", "Associate Pastor", "gabriel-ngugi")]


def leaders():
    li = "".join(f'<li><a href="leadership.html#{i}"><b>{e(n)}</b><span>{e(r)}</span></a></li>' for n, r, i in LEADERS)
    return f"""<section class="fd al" aria-labelledby="al-h">
 <figure>{pic(L + "elijah-preaching", 800, 1600, 1600, 1004, "Rev. Elijah Mwangi preaching beside a spray of flowers at LCC", "(max-width:760px) 100vw, 60vw", "62% 30%")}</figure>
 <div><h2 id="al-h">The people who <em>lead us</em></h2>
 <ul>{li}</ul>
 <p><a class="fd-link" href="leadership.html">Meet our leadership{GO}</a></p></div>
</section>"""


# ------------------------------------------------------------------ the family ribbon
# Widths, seams and insets are design units at a height of 560. A seam's number is how far its top leans to the right of its foot.
M = "ministries.html#"
GROUPS = [
    ("eagles", "Eagles", "Men’s ministry", 560, 70, 46, 0, [(X + "eagles-two", 760, 1500, "Two men in suits talk in the church grounds", "58% 30%", 0)]),
    ("daughters-of-faith", "Daughters of Faith", "Women’s ministry", 620, -60, 0, 34, [(X + "women-six", 760, 1500, "Six women from LCC stand arm in arm, smiling", "46% 30%", 0)]),
    ("youth-ablaze", "Youth Ablaze", "Youth ministry", 560, 84, 30, 0, [(X + "youth-dance", 760, 1500, "Young people dance on the grass at a retreat", "60% 50%", 0)]),
    ("kingdom-kids", "Kingdom Kids", "Children’s ministry", 860, -84, 0, 0, [(X + "kids-stage", 760, 1500, "Children in white shirts and gloves lift their hands with their leader on the LCC stage", "50% 40%", 0)]),
    ("mission-and-discipleship", "Evangelism & Mission", "Mission and Discipleship (EDM)", 1200, 0, 26, 0,
     [(X + "evan-market", 760, 1500, "An LCC team member talks with a trader at a market", "50% 22%", 0), (X + "edm-truck", 800, 1900, "The LCC mission truck, Missioner One, on the road at dusk", "20% 50%", 430)]),
]
GAP = 12


def ribbon(tag="h2"):
    r = lambda n: f"calc({n}*var(--r))"
    li, at, left, kids = "", 0, 0, 0
    for slug, name, who, w, seam, top, foot, pics in GROUPS:
        a, b, c, d = max(left, 0), max(-left, 0), max(-seam, 0), max(seam, 0)
        shape = f"polygon({r(a)} {r(top)},calc(100% - {r(c)}) {r(top)},calc(100% - {r(d)}) calc(100% - {r(foot)}),{r(b)} calc(100% - {r(foot)}))"
        if slug == "kingdom-kids":
            kids = at + w / 2
        imgs = "".join(f'<span class="rb-p{" rb-2" if cut else ""}"{f" style={chr(34)}--c:{r(cut)}{chr(34)}" if cut else ""}>{pic(p, s, m, 1500, 1000, alt, "(max-width:760px) 110vw, 64vw", pos)}</span>' for p, s, m, alt, pos, cut in pics)
        li += f'<li style="width:{r(w)};margin-left:{r(GAP - abs(left)) if at else 0};--s:{shape};--f:{r(foot)};--i:{r(b)}"><a href="{M}{slug}"><span class="rb-s">{imgs}</span><span class="rb-t"><b>{e(name)}</b><span>{e(who)}</span></span></a></li>'
        at += w - abs(seam) + GAP
        left = seam
    total = at - GAP
    return f"""<section class="fd rb" aria-labelledby="rb-h" data-rb style="--k:{kids:g};--t:{total:g}">
 <div class="rb-say"><{tag} id="rb-h"><span>One church family.</span> <em>Six ways to belong.</em></{tag}>
 <p>Men, women, young people, children, the streets around us and the towns beyond. Find the people you will grow with, and the place where you will serve.</p></div>
 <div class="rb-win"><ul class="rb-track" aria-label="The ministries of LCC">{li}</ul></div>
</section>"""


def life():
    return f"""<p class="fd al-more"><a class="fd-link" href="departments.html">Serve in a department{GO}</a><a class="fd-link" href="home-churches.html">Find a home church{GO}</a><a class="fd-link" href="community-outreach.html">Our community outreach{GO}</a></p>"""


# ------------------------------------------------------------------ the Daily Devotion
def moment():
    return f"""<section class="fd am" aria-labelledby="am-h"><a href="daily-devotion.html">
 <figure><img src="{P}worship-open-hands-938.webp" srcset="{P}worship-open-hands-640.webp 640w, {P}worship-open-hands-938.webp 938w" sizes="(max-width:760px) 86vw, 420px" width="938" height="1173" alt="A worshipper stands with open hands during a service at LCC" loading="lazy" decoding="async"></figure>
 <div><h2 id="am-h">A Moment <em>in the Word</em></h2><p>Take a moment to pause, reflect on Scripture and grow in your walk with God.</p><blockquote>Thy word is a lamp unto my feet, and a light unto my path. <cite>Psalm 119:105</cite></blockquote><span class="btn ah-go">Read Daily Devotion</span></div></a>
</section>"""


# ------------------------------------------------------------------ join the family
def join(C):
    sun = "".join(f'<div><dt>{e(i["name"])}</dt><dd>{e(i["time"].split(" ")[0])}<small> to {e(i["time"].split(" – ")[-1])}</small></dd></div>' for i in C["services"]["items"] if i["day"] == "Sunday")
    gmap = f'https://www.google.com/maps/search/?api=1&amp;query={e(C["contact"]["maps_query"]).replace(" ", "+")}'
    return f"""<section class="fd aj" aria-labelledby="aj-h">
 <figure><img src="{P}courtyard-after-service-1920.webp" srcset="{P}courtyard-after-service-640.webp 640w, {P}courtyard-after-service-1280.webp 1280w, {P}courtyard-after-service-1920.webp 1920w" sizes="(max-width:760px) 130vw, 80vw" alt="Church members gather in the courtyard after a Sunday service at LCC" width="1920" height="1280" loading="lazy" decoding="async"></figure>
 <div><h2 id="aj-h">There is room for <em>you here.</em></h2>
 <dl aria-label="Every Sunday">{sun}</dl>
 <p class="aj-do"><a class="btn ah-go" href="visit.html">Plan your visit</a><a class="fd-link" href="{gmap}" {NEW}>Get directions{TAB}</a><a class="fd-link" href="{LIVE}">Watch Live</a></p></div>
</section>"""
