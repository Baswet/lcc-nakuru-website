"""Coming of Age, the rite of passage at LCC: a red staircase that opens the picture, grows the verse and carries the journey.

Facts, films, permissions and open questions: design-research/lcc-rite-of-passage/. Styles: assets/css/rites.css. Behaviour: assets/js/rites.js.
Only frames in which no young person's face can be recognised are used.
"""
import html
from family_pages import ask_form

e = lambda s: html.escape(str(s), quote=True)
CSS = '\n<link rel="stylesheet" href="assets/css/rites.css">'
JS = '\n<script src="assets/js/rites.js" defer></script>'
D = "assets/img/rite/"
LCC = "VGk3LhuTbck"
UN = "ZOnB24xI7cM"


def pic(n, alt, sizes, pos="50% 50%", eager=False):
    h = 1080 if n in ("room", "rows", "pastor") else 1075
    h = round(1900 * 9 / 16) if n in ("room", "rows", "pastor") else h
    return (f'<img src="{D}{n}-1900.webp" srcset="{D}{n}-960.webp 960w, {D}{n}-1900.webp 1900w" sizes="{sizes}" width="1900" height="{h}" alt="{e(alt)}" style="object-position:{pos}" '
            + ('fetchpriority="high"' if eager else 'loading="lazy"') + ' decoding="async">')


STEPS = [("Received", "About 50 young men came into the programme on 15 November 2026."),
         ("Taught", "There were times of instruction, and men who sat with them in their classes."),
         ("Heard", "In front of the church they spoke a verse and a pledge together."),
         ("Prayed for", "The pastor commissioned them while parents, friends and the church raised their hands."),
         ("Welcomed home", "Certificates, and a handover back to the parents who had brought them.")]
WHO = [("pastor", "The pastor", "Rev. Elijah Mwangi spoke to them “as your father and as your pastor”."),
       ("mentor", "The mentors", "A team of men took care of the young men and sat with them in class."),
       ("son", "The young men", "They stood together as one group, in white."),
       ("home", "Family and church", "Parents chose to bring their sons. The whole church prayed over them.")]


def passage():
    """The oldest shape of a rite of passage, drawn: a young person leaves the group, is held by a ring of elders, and returns to a wider circle."""
    import math
    ring = lambda cx, cy, r, n, d, c, o=0: "".join(f'<circle cx="{cx + r * math.cos(o + i * 2 * math.pi / n):.1f}" cy="{cy + r * math.sin(o + i * 2 * math.pi / n):.1f}" r="{d}" fill="{c}"/>' for i in range(n))
    return (f'<svg viewBox="0 0 1320 420" aria-hidden="true"><path class="rt-path" d="M180 210H1140" fill="none" stroke="#D3202E" stroke-width="5"/>'
            f'<g>{ring(180, 210, 96, 9, 21, "#120D10", .35)}<circle cx="180" cy="210" r="25" fill="#D3202E"/></g>'
            f'<g><circle cx="660" cy="210" r="152" fill="#120D10"/>{ring(660, 210, 108, 7, 27, "#F8F5F0", -1.57)}<circle cx="660" cy="210" r="36" fill="#D3202E"/></g>'
            f'<g><circle cx="1140" cy="210" r="196" fill="#D3202E"/>{ring(1140, 210, 152, 16, 20, "#F8F5F0")}{ring(1140, 210, 94, 9, 20, "#F8F5F0", .2)}<circle cx="1140" cy="210" r="50" fill="#120D10"/></g></svg>')


def rites(C):
    CT = C["contact"]
    tel, num = e(CT["phone_intl"]), e(CT["phone"])
    steps = "".join(f'<li style="--n:{i}"><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(STEPS))
    who = "".join(f'<li class="rt-{k}"><h3>{a}</h3><p>{b}</p></li>' for k, a, b in WHO)
    form = ask_form(["rites"], "rt-a", "Send my question", ("parent", "serve", "other"), note="Please leave out the boy’s name and any health details.", email=False)
    play = lambda v, s, t, label, sub: f'<button type="button" data-rt="{v}" data-s="{s}" data-e="{t}"><i aria-hidden="true"></i><span><b>{label}</b><small>{sub}</small></span></button>'
    return f"""<div class="sv rt">
<section class="rt-hero" aria-labelledby="h"><div class="rt-name"><h1 id="h">Coming <br>of Age</h1><p>The rite of passage for boys at Life Celebration Centre, led by the Sons of Faith.</p><p class="sv-act"><a class="rt-btn" href="#ask">Ask about the next one</a><a class="rt-lnk" href="#film">See the day</a></p></div>
<figure>{pic("prayer", "Mentors in dark suits rest their hands on the shoulders of young men in white shirts while Rev. Elijah Mwangi prays", "100vw", "50% 100%", True)}</figure></section>
<section class="rt-verse" aria-label="1 Corinthians 13:11"><blockquote><p><span>When I was a child, I spake as a child,</span> <span>I understood as a child,</span> <span>I thought as a child:</span> <span>but when I became</span> <em>a man,</em> <span class="rt-last">I put away childish things.</span></p></blockquote><p>1 Corinthians 13:11, KJV. On 29 November 2026 the young men of Coming of Age said this verse together in front of the church.</p></section>
<section class="rt-mean" aria-labelledby="m"><header><h2 id="m">What is a rite of passage?</h2><p>It is a community’s way of saying to a young person: we saw you grow, and we are ready to trust you.</p></header>{passage()}<ol><li><h3>Set apart</h3><p>He steps away from ordinary days.</p></li><li><h3>Taught</h3><p>Older people pass on what they know.</p></li><li><h3>Welcomed back</h3><p>He returns, and is received as someone who can carry more.</p></li></ol></section>
<section class="rt-cult" aria-labelledby="c"><div><h2 id="c">Kenya has many ways of marking it</h2><p>Every community has its own customs, and they are not all the same. In this film from UNESCO, Maasai speakers describe theirs, and how elders stay close to the boys and teach them.</p><p>At LCC the passage is made with Scripture, mentors and prayer.</p></div><figure class="rt-frame" data-rt-frame><svg viewBox="0 0 640 360" aria-hidden="true"><path d="M0 0h640v360H0z" fill="#8E1420"/>{"".join(f'<ellipse cx="320" cy="180" rx="{r}" ry="{round(r * .62)}" fill="none" stroke="{c}" stroke-width="15" stroke-dasharray="{d} 5"/>' for r, c, d in ((290, "#F8F5F0", 24), (256, "#120D10", 12), (222, "#E8871E", 18), (188, "#F8F5F0", 9), (154, "#24338A", 20), (120, "#D3202E", 12)))}</svg>{play(UN, 103, 143, "Play 40 seconds", "Elders and boys among the Maasai")}<figcaption>Film by UNESCO, 2018. It is not an LCC film. <a href="https://www.youtube.com/watch?v={UN}" rel="noopener" target="_blank">Watch it in full on YouTube</a></figcaption></figure></section>
<section class="rt-walk" aria-labelledby="w"><header><h2 id="w">Two weeks in November</h2><p>How Coming of Age 2026 went, one step at a time.</p></header><ol>{steps}</ol></section>
<section class="rt-film" id="film" aria-labelledby="f"><h2 id="f">The day they were sent</h2><figure class="rt-frame" data-rt-frame>{pic("rows", "Rows of young men in white shirts stand with their mentors on the red steps, facing the pastor", "(max-width:760px) 100vw, 72vw", "40% 50%")}<figcaption>Sunday service, 29 November 2026, from LCC’s own channel. <a href="https://www.youtube.com/watch?v={LCC}&amp;t=4402s" rel="noopener" target="_blank">Open the service on YouTube</a></figcaption></figure>
<div class="rt-cues">{play(LCC, 4402, 4704, "The pastor’s charge", "5 minutes")}{play(LCC, 4706, 4790, "The church prays", "1 minute 24 seconds")}</div></section>
<section class="rt-voice" aria-label="Words from the day"><figure>{pic("pastor", "Rev. Elijah Mwangi speaks to the young men from the red steps", "(max-width:760px) 100vw, 56vw", "58% 40%")}</figure><div><blockquote><p>“You are of age now.”</p><cite>Rev. Elijah Mwangi, to the young men</cite></blockquote><div class="rt-next"><h3>The next voice could be yours</h3><p>Were you part of it, as a young man, a parent or a mentor? We would love to hear what it meant to you. For anyone under 18, a parent or guardian should write to us first. No story goes on this site without your agreement.</p><a class="rt-lnk" href="testimonies.html#share">Share your story</a></div></div></section>
<section class="rt-who" aria-labelledby="p"><h2 id="p">Nobody grows up alone</h2><figure>{pic("room", "The young men stand together during the prayer. Mentors behind them, the pastor in front and church members at the side all stretch out their hands", "100vw", "50% 100%")}</figure><ul>{who}</ul></section>
<section class="rt-ask" id="ask" aria-labelledby="rt-a"><div><h2 id="rt-a">Is it time for your son?</h2><p>Ask us anything: who will be with the boys, how they are looked after, what they will learn and what it costs. The next dates will be announced in church and on this site.</p><p>Men who would like to walk with a boy can write to us here too.</p><p><a class="rt-tel" href="tel:{tel}">{num}</a></p></div>{form}</section>
<section class="rt-end"><figure>{pic("hands", "Mentors lift their hands over the young men as the pastor stretches out his arm in prayer", "100vw", "50% 70%")}</figure><p>“Give us a boy, <br>we give you <em>a man.</em>”</p><small>Sons of Faith, Coming of Age 2026</small></section>
</div>"""
