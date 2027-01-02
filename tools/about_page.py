"""About: one dark journey. Hero ("The Family Album"), leadership, church life, the invitation; and the family ribbon,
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


# ------------------------------------------------------------------ the hero: "The Family Album" (2 Jan 2027)
# An editorial split. Words on the left; on the right three LCC photographs laid like prints on a table: the congregation
# at worship leads, the Lead Pastor and two friends after service support it. Record: design-references/about-hero/.
H = "assets/img/about-hero/"
HERO_SAY = "We are a family of faith, a place of growth, care and transformation. Rooted in Nakuru and committed to sharing the love of Christ with our community and the nations."


def hero(C):
    def shot(cls, stem, ws, w, h, sizes, alt, no, word, first=False):
        src = ", ".join(f"{H}{stem}-{x}.webp {x}w" for x in ws)
        how = 'fetchpriority="high"' if first else 'loading="lazy"'
        return (f'<figure class="ae-p {cls}"><span class="ae-cut"><img src="{H}{stem}-{ws[-1]}.webp" srcset="{src}" sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {how} decoding="async"></span>'
                f'<figcaption><b>{no}</b> {word}</figcaption></figure>')
    art = (shot("ae-1", "worship", (480, 760, 1220), 1220, 1066, "(max-width:760px) 110vw, (max-width:999px) 90vw, 56vw", "The LCC congregation stands in worship, hands lifted and faces full of joy", "01", "Worship", True)
           + shot("ae-2", "word", (300, 560), 560, 840, "(max-width:760px) 34vw, (max-width:999px) 30vw, 16vw", "Rev. Elijah Mwangi, Lead Pastor of LCC, preaching with a microphone in his hand", "02", "The Word")
           + shot("ae-3", "fellowship", (280, 520), 520, 657, "(max-width:760px) 28vw, (max-width:999px) 22vw, 12vw", "Two women from LCC walk out of the service together, laughing", "03", "Family"))
    return f"""<section class="fd ae" aria-labelledby="ab-h">
 <div class="ae-say">
  <p class="ae-tag">Life Celebration Centre <i>·</i> Nakuru, Kenya</p>
  <h1 id="ab-h"><span><span>We are the</span></span> <span><span>Life Celebration</span></span> <span><span><em>family.</em></span></span></h1>
  <p class="ae-lead">{e(HERO_SAY)}</p>
  <p class="ae-do"><a class="btn ah-go" href="#story">Discover our story{GO}</a><a class="btn ae-ghost" href="visit.html">Join us this Sunday</a></p>
  <dl class="ae-facts"><div><dt>Founded</dt><dd>1983</dd></div><div><dt>Our home</dt><dd>General Kariba Street, Freehold, Nakuru</dd></div><div><dt>Lead Pastor</dt><dd>Rev. Elijah Mwangi</dd></div></dl>
 </div>
 <div class="ae-art">{art}</div>
 <p class="ae-sign"><span>Transforming Nations for Christ</span></p>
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
