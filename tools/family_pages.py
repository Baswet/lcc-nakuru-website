"""Kingdom Kids, Youth Ablaze (with The Dynamites) and Momentum: one page each, reached from ministries.html.

Group names, ages and scriptures were supplied by LCC and live in data/content.json under "groups", so the office
can change them in one place. Bible text is the KJV. Evidence and open questions: research/ministries-more/REGISTER.md.
Shapes are drawn here in code; no illustration stands for a real child or a real LCC participant.
"""
import html
from departments_page import img, field, GO

e = lambda s: html.escape(str(s), quote=True)
R, N, B, T, G, C_, W = "#EE283B", "#060555", "#3A4BB0", "#AEBBF2", "#FFC94D", "#FFE9BF", "#FFFFFF"
SIX = "assets/img/six/"

# value -> label. The same list is checked again on the server (private/bootstrap.php, form "ask").
ABOUT = {"mappers": "Mappers", "kingdom-kids": "Kingdom Kids", "grade-7-9": "Grade 7–9", "sprinters": "Sprinters", "youth-ablaze": "Youth Ablaze", "dynamites": "The Dynamites",
         "momentum": "Momentum", "academy": "Kings Crest Academy", "rites": "Rites of Passage", "books": "Books and publications", "truth-tv": "Truth TV"}
WHO = {"parent": "I am a parent or guardian", "self": "I am asking for myself", "serve": "I would like to serve", "other": "Something else"}


def crumbs(here, up="ministries.html", name="Ministries"):
    return f'<nav class="fx-crumb" aria-label="Breadcrumb"><ol><li><a href="./">Home</a></li><li><a href="{up}">{name}</a></li><li aria-current="page">{here}</li></ol></nav>'


def choose(id_, name, label, opts, pre=""):
    o = "".join(f'<option value="{k}"{" selected" if k == pre else ""}>{e(v)}</option>' for k, v in opts)
    return f'<div class="sv-f"><label for="{id_}">{label} <b class="rq">*</b></label><select id="{id_}" name="{name}" required aria-describedby="{id_}-e"><option value="">Choose one</option>{o}</select><p class="sv-e" id="{id_}-e"></p></div>'


def consent(id_, text):
    return f'<div class="sv-f sv-ok"><input type="checkbox" id="{id_}" name="consent" value="yes" required aria-describedby="{id_}-e"><label for="{id_}">{text} <b class="rq">*</b></label><p class="sv-e" id="{id_}-e"></p></div>'


def ask_form(about, by, button="Send my question", who=("parent", "self", "serve", "other"), note="", email=True, msg="Your question", pre_who=""):
    """One short enquiry. about: list of keys from ABOUT; a single key is sent as a hidden field."""
    one = f'<input type="hidden" name="about" value="{about[0]}">' if len(about) == 1 else ""
    pick = "" if one else choose("q-about", "about", "I am asking about", [(k, ABOUT[k]) for k in about])
    return f"""<div class="fx-form"><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate aria-labelledby="{by}"><input type="hidden" name="type" value="ask">{one}<div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
 <div class="sv-two">{pick}{choose("q-who", "who", "Who is asking", [(k, WHO[k]) for k in who], pre_who)}{field("q-name", "name", "Full name", req=1, auto="name", mx=100)}{field("q-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("q-email", "email", "Email", auto="email", typ="email", mx=120) if email else ""}</div>
 {field("q-msg", "message", msg, req=1, mx=800, area=3, hint=note)}
 {consent("q-ok", "The church office may keep these details and contact me about my question.")}
 <p class="sv-priv">This is an enquiry, not a registration. It is kept privately for the church office. <a href="privacy.html">Privacy</a></p><p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>{button}</span></button></form>
 <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p></div></div>"""


# ---------------------------------------------------------------- Kingdom Kids: a kingdom built from toy blocks
def block(kind, c, r, a, b="none", s=120):
    """One toy block on a grid of s units. kind: sq ci ar dome tri qa qb qc qd dots check bars win"""
    x, y = c * s, r * s
    bg = f'<path d="M{x} {y}h{s}v{s}h-{s}z" fill="{b}"/>' if b != "none" else ""
    h = s / 2
    d = {"sq": f"M{x} {y}h{s}v{s}h-{s}z", "ci": f"M{x} {y + h}a{h} {h} 0 1 1 {s} 0a{h} {h} 0 1 1 -{s} 0z", "ar": f"M{x} {y + s}V{y + h}a{h} {h} 0 0 1 {s} 0V{y + s}z",
         "dome": f"M{x} {y + s}a{h} {h} 0 0 1 {s} 0z", "tri": f"M{x} {y + s}L{x + h} {y}L{x + s} {y + s}z", "qa": f"M{x} {y + s}A{s} {s} 0 0 1 {x + s} {y}V{y + s}z", "qb": f"M{x + s} {y + s}A{s} {s} 0 0 0 {x} {y}V{y + s}z",
         "qc": f"M{x} {y}A{s} {s} 0 0 0 {x + s} {y + s}V{y}z", "qd": f"M{x + s} {y}A{s} {s} 0 0 1 {x} {y + s}V{y}z"}.get(kind)
    if d:
        return f'{bg}<path d="{d}" fill="{a}"/>'
    if kind == "dots":
        return bg + "".join(f'<circle cx="{x + 20 + i * 40}" cy="{y + 20 + j * 40}" r="11" fill="{a}"/>' for i in range(3) for j in range(3))
    if kind == "check":
        return bg + "".join(f'<path d="M{x + i * 40} {y + j * 40}h40v40h-40z" fill="{a}"/>' for i in range(3) for j in range(3) if (i + j) % 2 == 0)
    if kind == "bars":
        return bg + "".join(f'<path d="M{x + i * 40} {y}h20v{s}h-20z" fill="{a}"/>' for i in range(3))
    if kind == "win":
        return f'{bg}<path d="M{x + 30} {y + s}V{y + 60}a30 30 0 0 1 60 0V{y + s}z" fill="{a}"/>'
    raise KeyError(kind)


def kingdom():
    L = [("ci", 0, 0.5, G), ("win", 0, 3, C_, R), ("dome", 0, 2, N), ("bars", 1, 3, W, B), ("sq", 1, 2, G), ("tri", 1, 1, R), ("ar", 2, 3, N, T), ("dots", 3, 3, W, R), ("win", 3, 2, G, N), ("dome", 3, 1, B),
         ("check", 9, 3, N, W), ("win", 9, 2, W, B), ("tri", 9, 1, G), ("ar", 10, 3, R, C_), ("qa", 11, 3, N, G), ("sq", 11, 2, T), ("dome", 11, 1, R), ("ci", 10, 0.3, T), ("ci", 2, 2, R)]
    P = "".join(f'<g class="kk-b" style="--i:{i}">{block(*(x + ("none",) * (5 - len(x))))}</g>' for i, x in enumerate(L))
    return f"""<svg class="kk-town" viewBox="0 0 1440 480" preserveAspectRatio="xMidYMax slice" role="img" aria-label="Children in white shirts and gloves lift their hands on the LCC stage, framed by a town of coloured building blocks">
 <defs><clipPath id="kk-arch"><path d="M480 480V300a300 300 0 0 1 600 0V480z"/></clipPath></defs>{P}
 <image href="{SIX}kids-stage-1500.webp" x="420" y="0" width="732" height="480" preserveAspectRatio="xMidYMid slice" clip-path="url(#kk-arch)"/></svg>"""


def g_map():
    """Mappers: a treasure map. The trail ends at a cross."""
    rings = "".join(f'<path d="M{300 - r} 300C{300 - r} {300 - r * .82:.0f} {300 - r * .4:.0f} {300 - r * 1.06:.0f} 300 {300 - r}S{300 + r * 1.08:.0f} {300 - r * .5:.0f} {300 + r} 300 {300 + r * .42:.0f} {300 + r * 1.05:.0f} 300 {300 + r} {300 - r} {300 + r * .7:.0f} {300 - r} 300z"/>' for r in (270, 214, 158, 102))
    return f"""<svg class="kk-map" viewBox="0 0 600 600" aria-hidden="true"><circle cx="300" cy="300" r="300" fill="{G}"/><g fill="none" stroke="{N}" stroke-opacity=".22" stroke-width="3">{rings}</g>
 <path class="kk-trail" d="M70 420C150 480 230 470 250 390S180 250 270 210 420 260 470 170" fill="none" stroke="{N}" stroke-width="13" stroke-linecap="round" stroke-dasharray="1 30"/>
 <path d="M60 372l34 48H26z" fill="{R}"/><path d="M196 330h60v60h-60z" fill="{B}"/><circle cx="286" cy="206" r="30" fill="{W}"/><path d="M470 84v104M430 122h80" stroke="{R}" stroke-width="22"/></svg>"""


def g_crown():
    a = "".join(f'<path d="M{i * 150} 420V{(210, 120, 40, 120, 210)[i]}a75 75 0 0 1 150 0V420z" fill="{(B, R, G, R, B)[i]}"/><path d="M{i * 150 + 40} 420V{(230, 150, 80, 150, 230)[i]}a35 35 0 0 1 70 0V420z" fill="{(T, W, N, W, T)[i]}"/>' for i in range(5))
    return f'<svg class="kk-crown" viewBox="0 -40 750 460" aria-hidden="true">{a}</svg>'


def g_turn():
    """Grade 7-9: a square turned by degrees until it becomes something new."""
    k = "".join(f'<path d="M100 100h400v400H100z" transform="rotate({i * 15} 300 300) scale({1 - i * .0})" fill="none" stroke="{c}" stroke-width="{9 if i else 14}"/>' for i, c in enumerate((B, "#5767BF", "#7F6FA8", "#B8506F", R, R)))
    return f'<svg class="kk-turn" viewBox="0 0 600 600" aria-hidden="true">{k}</svg>'


def g_track():
    lanes = "".join(f'<path d="M-40 {330 + i * 46}H760A{190 + i * 46} {190 + i * 46} 0 0 0 {760 + 190 + i * 46} 140V-40"/>' for i in range(5))
    return f'<svg class="kk-track" viewBox="0 0 1200 540" preserveAspectRatio="xMaxYMax meet" aria-hidden="true"><g fill="none" stroke="#fff" stroke-width="7">{lanes}</g><g class="kk-run"><circle cx="330" cy="353" r="17" fill="{G}"/><circle cx="560" cy="399" r="17" fill="#fff"/><circle cx="760" cy="445" r="17" fill="{N}"/></g></svg>'


def kids(C):
    CT, gr = C["contact"], {x["id"]: x for x in C["groups"]}

    def head(k):
        x = gr[k]
        ages = f'<p class="kk-age">{e(x["for"])}</p>' if x.get("for") else ""
        return f'{ages}<h3>{e(x["name"])}</h3>'

    verse = lambda k: f'<blockquote><p>“{e(gr[k]["verse"])}”</p><cite>{e(gr[k]["ref"])}, KJV</cite></blockquote>'
    return f"""<div class="sv sv-kids">
{crumbs("Kingdom Kids")}
<section class="kk-hero" aria-labelledby="h"><h1 id="h"><span>Little hearts.</span> <span>Big faith.</span></h1><div><p class="dq-lead">A kingdom of possibilities. Kingdom Kids is where the children of Life Celebration Centre meet Jesus, sing, ask and belong.</p><p class="sv-act"><a class="btn btn-clay" href="#ask">Bring your child</a><a class="sv-go" href="#groups">Find their group {GO}</a></p></div>{kingdom()}</section>
<section class="kk-groups" id="groups" aria-labelledby="g"><h2 id="g">Four groups. <em>One kingdom.</em></h2>
 <article class="kk-mappers" id="mappers" data-in>{g_map()}<div>{head("mappers")}<p class="dq-lead">Every explorer starts with a small step and somebody to hold on to.</p>{verse("mappers")}</div></article>
 <article class="kk-kk" id="kingdom-kids" data-in><div>{head("kingdom-kids")}<p class="dq-lead">Stories, songs and questions that a child can carry home and keep.</p>{verse("kingdom-kids")}</div>{g_crown()}</article>
 <article class="kk-g79" id="grade-7-9" data-in><figure>{img("g-teens", "Rev. Elijah Mwangi speaks with open hands in a classroom decorated with balloons", "(max-width:760px) 88vw, 46vw", pos="50% 30%")}<figcaption>The Teens Class was dedicated to the Lord in November 2026.</figcaption></figure><div>{g_turn()}{head("grade-7-9")}<p class="dq-lead">Everything is changing: school, friends, voice, questions. God is not surprised by any of it.</p>{verse("grade-7-9")}</div></article>
 <article class="kk-spr" id="sprinters" data-in>{g_track()}<div>{head("sprinters")}<p class="dq-lead">On Thanksgiving Sunday 2026 the Sprinters thanked the church for teaching them to run the race of faith without getting tired.</p>{verse("sprinters")}</div></article>
</section>
<section class="kk-do" aria-labelledby="d"><h2 id="d">What have they been up to?</h2><ul>
 <li class="a"><b>Singing and dancing</b><p>They sang for the whole church on Thanksgiving Sunday, and danced online when church moved home in 2020.</p><a class="sv-go" href="https://www.youtube.com/watch?v=xaMEWQ9XVwo" rel="noopener" target="_blank">Watch the dance {GO}</a></li>
 <li class="b"><b>Talking about real things</b><p>Lessons have taken on anger and bitterness, in words a child can use.</p><a class="sv-go" href="https://www.youtube.com/watch?v=_bbFu6q98pM" rel="noopener" target="_blank">Watch the lesson on anger {GO}</a></li>
 <li class="c"><b>Learning by surprise</b><p>Sometimes the way into a big truth is a small trick.</p><a class="sv-go" href="https://www.youtube.com/watch?v=gPHFMEocR-8" rel="noopener" target="_blank">See how it is done {GO}</a></li>
 <li class="d"><b>Saying thank you</b><p>In 2026 they gave speeches, and brought a gift for their pastors.</p></li></ul></section>
<section class="kk-home" aria-labelledby="p"><div><h2 id="p">For mums, dads and guardians</h2><p class="dq-lead">You know your child best. We would like to know them too.</p></div>
 <dl><div><dt>On your first Sunday</dt><dd>Come a little early and tell an usher you have children with you. They will walk you to the right class.</dd></div><div><dt>If you are not sure which group</dt><dd>Ask. Age, school class and friends all matter, and a leader can help you choose.</dd></div><div><dt>If your child needs extra care</dt><dd>Please tell a leader in person. Do not put health details in an online form.</dd></div><div><dt>Photographs</dt><dd>We share a picture of a child only when a parent or guardian has agreed.</dd></div></dl></section>
<section class="kk-ask" id="ask" aria-labelledby="a"><div><h2 id="a">Bring your child. Or bring your gifts.</h2><p>Tell us which group you are asking about, and someone will call you back. Anyone who offers to serve with children meets the church first.</p><p>Prefer to talk? <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p></div>
 {ask_form(["mappers", "kingdom-kids", "grade-7-9", "sprinters"], "a", who=("parent", "serve", "other"), note="Please do not give your child’s name, school or health details here.", email=False)}</section>
</div>"""


# ---------------------------------------------------------------- Youth Ablaze: a fire built from shards
def flame():
    """Photographs and colour in one triangulated flame."""
    big = [("ya1", "720,40 420,600 960,520", f"{SIX}youth-dance-1500.webp", 400, 30, 570, 580), ("ya2", "420,600 960,520 760,980", f"{SIX}youth-ring-1900.webp", 400, 500, 580, 490), ("ya3", "960,520 1210,300 1130,860", "assets/img/serve/g-deck-1800.webp", 900, 280, 420, 600)]
    clip = "".join(f'<clipPath id="{i}"><path d="M{p.replace(" ", "L")}z"/></clipPath>' for i, p, *_ in big)
    pics = "".join(f'<image href="{h}" x="{x}" y="{y}" width="{w}" height="{hh}" preserveAspectRatio="xMidYMid slice" clip-path="url(#{i})"/>' for i, _, h, x, y, w, hh in big)
    sh = [("420,600 250,330 560,340", R), ("250,330 420,600 210,720", "#FF6A3D"), ("210,720 420,600 760,980", R), ("210,720 760,980 430,1010", "#A31223"), ("960,520 1130,860 760,980", R), ("720,40 960,520 1000,250", G), ("1000,250 960,520 1210,300", R), ("1130,860 760,980 1010,1010", "#A31223"), ("560,340 720,40 640,130", "#FF6A3D"), ("1210,300 1130,860 1290,640", "#A31223"),
          ("150,560 190,470 230,600", G), ("1300,250 1360,150 1375,290", G), ("330,190 380,90 420,210", R), ("1090,150 1120,60 1160,170", "#FF6A3D"), ("80,810 150,760 130,870", R), ("1370,800 1410,700 1430,820", R)]
    s = "".join(f'<path class="ya-s" style="--i:{i}" d="M{p.replace(" ", "L")}z" fill="{c}"/>' for i, (p, c) in enumerate(sh))
    return f'<svg class="ya-fire" viewBox="0 0 1440 1010" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Young people from LCC dance on the grass, join hands in a great ring and play music, inside a flame made of triangles"><defs>{clip}</defs>{s}{pics}</svg>'


def burst():
    import math
    w = "".join(f'<path d="M0 900L{1700 * math.cos(math.radians(a)):.0f} {900 - 1700 * math.sin(math.radians(a)):.0f}L{1700 * math.cos(math.radians(a + d)):.0f} {900 - 1700 * math.sin(math.radians(a + d)):.0f}z" fill="{c}"/>' for a, d, c in ((4, 5, "#A31223"), (14, 8, "#EE283B"), (27, 4, "#FF6A3D"), (36, 9, "#A31223"), (50, 5, "#EE283B"), (60, 3, "#FF6A3D"), (68, 8, "#A31223"), (81, 5, "#EE283B")))
    return f'<svg class="ya-burst" viewBox="0 0 1440 900" preserveAspectRatio="xMinYMax slice" aria-hidden="true">{w}</svg>'


def youth(C):
    CT, dy = C["contact"], next(x for x in C["groups"] if x["id"] == "dynamites")
    return f"""<div class="sv sv-youth">
<section class="ya-hero" aria-labelledby="h">{crumbs("Youth Ablaze")}{flame()}<h1 id="h"><span>Youth</span> <span>Ablaze</span></h1></section>
<section class="ya-when" id="sunday" aria-labelledby="w"><p class="ya-wk">Every Sunday</p><h2 id="w"><span>1:00</span> <i>pm to</i> <span>2:30</span> <i>pm</i></h2><div><p><b>Youth Ablaze is a Sunday service of Life Celebration Centre,</b> after the First and Second Services.</p><p>LCC Youth Chapel, along Kariba Road, Nakuru. <a href="visit.html">Plan your visit</a></p></div></section>
<section class="ya-say"><p class="ya-motto"><span>Faith.</span> <span>Fire.</span> <span>Impact.</span></p><div><p class="dq-lead">You do not have to wait until you are older for God to use you.</p><p>Youth Ablaze is the youth ministry of LCC. We gather every Sunday to worship, open the Bible, ask the hard questions and turn up for one another, so that young people grow in Christ and take their place in the church.</p><p class="sv-act"><a class="btn btn-clay" href="#ask">Come and join us</a><a class="sv-go" href="#dynamites">Meet The Dynamites {GO}</a></p></div></section>
<section class="ya-dyn" id="dynamites" aria-labelledby="y" data-in>{burst()}<div class="ya-dt"><p class="ya-kin">Inside Youth Ablaze</p><h2 id="y"><span>The</span> <span>Dynamites</span></h2></div><p class="ya-age"><b>{e(dy["for"])}</b><span>years old</span></p>
 <div class="ya-dv"><p class="dq-lead">First job, first rent, first real heartbreak, first time leading anything. Your twenties are loud. Walk through them with people who pray.</p><blockquote><p>“{e(dy["verse"])}”</p><cite>{e(dy["ref"])}, KJV</cite></blockquote></div></section>
<section class="ya-grow" aria-labelledby="t"><figure data-in><img src="{SIX}youth-circle-960.webp" srcset="{SIX}youth-circle-480.webp 480w, {SIX}youth-circle-960.webp 960w" sizes="(max-width:760px) 100vw, 46vw" width="960" height="576" alt="Young people sit in a circle on the grass while a leader teaches" loading="lazy" decoding="async"></figure>
 <div><h2 id="t">Grow with us</h2><dl><div><dt>Worship</dt><dd>Sing, pray and give God your whole heart.</dd></div><div><dt>The Word</dt><dd>Open the Bible and let it answer real life.</dd></div><div><dt>Fellowship</dt><dd>Find friends who are walking the same road.</dd></div><div><dt>Discipleship</dt><dd>Follow Jesus closely, and help someone else begin.</dd></div><div><dt>Take part</dt><dd>Bring your gift and serve in the life of the church.</dd></div></dl></div></section>
<section class="ya-see" aria-label="Photographs"><figure class="a">{img("g-deck", "A young man at a music deck throws his arms wide and smiles", "(max-width:760px) 92vw, 60vw", pos="60% 30%")}</figure><figure class="b">{img("g-team", "Young adults clap and sing on a roadside during an outreach", "(max-width:760px) 70vw, 42vw", pos="60% 40%")}</figure><p>Dance on the grass. Sing on the roadside. Same fire.</p></section>
<section class="ya-ask" id="ask" aria-labelledby="a"><div><h2 id="a">Bring a friend. Or come and find one.</h2><p>Tell us a little about you, and someone from Youth Ablaze will be in touch.</p><p>If you are under 18, please ask a parent or guardian to fill this in with you.</p><p><a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p></div>{ask_form(["youth-ablaze", "dynamites"], "a", "Count me in", ("self", "parent", "serve", "other"), msg="What would you like us to know?")}</section>
</div>"""


# ---------------------------------------------------------------- Momentum: three paces, one long arc
def arcs():
    a = "".join(f'<path d="M{-60 + i * 52} 900A{1040 - i * 52} {820 - i * 44} 0 0 1 {980 + i * 8} {60 + i * 46}" style="--i:{i}"/>' for i in range(11))
    return f'<svg class="mo-arcs" viewBox="0 0 1440 900" preserveAspectRatio="xMaxYMax slice" aria-hidden="true"><g fill="none" stroke="#24338A" stroke-width="2.5" stroke-opacity=".28">{a}</g><path d="M1440 900V330A570 570 0 0 0 870 900z" fill="#24338A"/><path d="M1440 900V520A380 380 0 0 0 1060 900z" fill="#060555"/><path d="M1440 900V710A190 190 0 0 0 1250 900z" fill="#CC1B2D"/></svg>'


def momentum(C):
    CT, m = C["contact"], next(x for x in C["groups"] if x["id"] == "momentum")
    return f"""<div class="sv sv-mo">
<section class="mo-hero" aria-labelledby="h">{crumbs("Momentum")}{arcs()}<div class="mo-t"><h1 id="h">Momentum</h1><p class="dq-lead">A community for adults aged 31 and above who are not married.</p><p class="sv-act"><a class="btn btn-clay" href="#ask">Ask about Momentum</a></p></div></section>
<section class="mo-word" aria-labelledby="v" data-in><h2 id="v" class="sr-only">Isaiah 40:31</h2><svg viewBox="0 0 1440 640" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M0 612C480 604 960 520 1440 330"/></svg>
 <p class="w">They that wait upon the Lord shall renew their strength;</p><p class="a">they shall <b>mount up</b> with wings as eagles;</p><p class="b">they shall <b>run,</b> and not be weary;</p><p class="c">and they shall <b>walk,</b> and not faint.</p><cite>Isaiah 40:31, KJV</cite></section>
<section class="mo-now"><h2>Your life is not a <em>waiting room.</em></h2><div><p class="dq-lead">There is work to do well, people to love, a God to know, and a church that needs what you carry.</p><p>Momentum gives that its own space in the LCC family: friendship with people at the same stage, Scripture for the life you are living now, and prayer for whatever comes next.</p></div></section>
<section class="mo-three" aria-label="What Momentum is for"><div><h3>Grow</h3><p>Open the Bible with adults who bring real questions to it.</p></div><div><h3>Belong</h3><p>Be known by name, and missed when you are away.</p></div><div><h3>Give</h3><p>Put your experience to work in the church and beyond it.</p></div></section>
<section class="mo-ask" id="ask" aria-labelledby="a"><div><h2 id="a">Start a conversation</h2><p>Ask when Momentum next meets, or simply say hello. You do not need to explain your story to belong here.</p><p><a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p></div>{ask_form(["momentum"], "a", "Send my message", ("self", "serve", "other"), msg="Your message")}</section>
</div>"""


def pages(C):
    return [("kingdom-kids.html", "Kingdom Kids", "Kingdom Kids at LCC Nakuru: Mappers, Kingdom Kids, Grade 7–9 and Sprinters. Find your child’s group and ask a question before you come.", kids(C)),
            ("youth-ablaze.html", "Youth Ablaze", "Youth Ablaze, the youth service of LCC Nakuru: every Sunday, 1:00 pm to 2:30 pm. Worship, Bible teaching and fellowship for young people. Faith. Fire. Impact.", youth(C)),
            ("momentum.html", "Momentum", "Momentum at LCC Nakuru: a community for adults aged 31 and above who are not married. Isaiah 40:31.", momentum(C))]
