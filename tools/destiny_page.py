"""Child of Destiny. One idea: a child who is given a number on a shirt belongs to a team, and the red carpet runs from the photograph through the page.

Facts: the church's Child of Destiny brief (29 December 2026), the church's own Facebook post of 19 August 2018, and the former students' films.
Sources, consent notes and open questions: research/child-of-destiny/REPORT.md. Styles: assets/css/destiny.css. Behaviour: assets/js/destiny.js
"""
import html
from departments_page import field, GO

e = lambda s: html.escape(str(s), quote=True)
CSS = '\n<link rel="stylesheet" href="assets/css/destiny.css">'
JS = '\n<script src="assets/js/destiny.js" defer></script>'
EXT = 'rel="noopener" target="_blank"'
D = "assets/img/cod/"
POST = "https://www.facebook.com/LifeCelebrationCentre/posts/pfbid02Rkb4rPxBbRqu2QaaNVqYptvvQ8WLeY7jJThUfa2oHgnMaVRCj9DiPbxa4fPYPss2l"
ALUMNI = "https://www.youtube.com/@KE357_NAKURU_ALUMNI"

# the church's own photographs, in the order of the day: file, what the picture shows, caption
DAY = [("cups", "Four gold trophies standing on the blue steps of the church platform", "Four cups are waiting on the platform steps."),
       ("enter", "Footballers in yellow shirts walking across the red carpet at the front of the church", "The footballers come in, still in their boots."),
       ("carry", "Two players in pink carrying a trophy past the front row", "A second team brings in a cup of its own."),
       ("line", "A team in pink standing in a line behind their trophy", "They stand in one line, so that everyone is seen."),
       ("present", "A trophy being handed to the team in yellow", "One cup needs a great many hands."),
       ("inscription", "The plate on a trophy: 2018 Upper Rift Valley Region, Foot Ball Boys, Senior, Winners", "Upper Rift Valley Region, 2018. Senior boys, winners."),
       ("blue", "Players in blue shirts walking to the platform, seen from behind", "The blue team takes its turn on the carpet."),
       ("pray", "Players in blue standing in front of the platform while a pastor holds up their trophy", "And there is a cup waiting for them too."),
       ("raise", "A pastor praying with one hand raised", "The church prays with them.")]


def pic(n, alt, w, h, small, sizes, cls="", eager=False, pos=""):
    return (f'<img{f" class={cls}" if cls else ""} src="{D}{n}-{w}.webp"{f""" srcset="{D}{n}-{small}.webp {small}w, {D}{n}-{w}.webp {w}w" sizes="{sizes}" """ if small else " "}width="{w}" height="{h}" alt="{e(alt)}"'
            f'{f""" style="object-position:{pos}" """ if pos else ""}{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


def shirt(num, plus=False):
    """The back of a football shirt, as the team wore it in 2018."""
    size = {3: 98, 4: 82, 6: 58}[len(num + "+" * plus)]
    return (f'<svg viewBox="0 0 400 430" aria-hidden="true"><path class="k" d="M138 22C168 46 232 46 262 22L322 44 394 128 338 180 311 152 317 412H83L89 152 62 180 6 128 78 44Z"/>'
            '<path class="t" d="M138 22C168 46 232 46 262 22M12 121l55 51M388 121l-55 51M94 184l-3 226M306 184l3 226"/>'
            f'<text x="200" y="{250 if size > 60 else 238}" text-anchor="middle" font-size="{size}">{num}{f"""<tspan dy="{-size * .2:.0f}" font-size="{size * .62:.0f}">+</tspan>""" if plus else ""}</text></svg>')


def render(C, back, welfare, select, form, consent):
    CT, SO = C["contact"], C["social"]
    values = ["Integrity", "Excellence", "Service", "Accountability", "Teamwork", "Respect for one another", "People participation and local ownership", "The Great Commission"]
    slides = "".join(f'<li><figure>{pic(n, a, 1500, 1000, 800, "(max-width:760px) 100vw, 1000px")}<figcaption>{e(c)}</figcaption></figure></li>' for n, a, c in DAY)
    kinds = [("financial", "Financial support"), ("education", "Education"), ("health", "Health"), ("materials", "Learning materials"), ("talent", "Coaching or talent"), ("partner", "Partnership"), ("other", "Something else")]
    fields = f"""<div class="sv-two">{field("s-name", "name", "Full name", req=1, auto="name", mx=100)}{field("s-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("s-email", "email", "Email", auto="email", typ="email", mx=120)}{select("s-kind", "support", "How you would like to help", kinds)}</div>
 {field("s-msg", "message", "Your message", req=1, mx=800, area=3, hint="Please do not include a child’s name, school or photograph.")}
 {consent("s-ok", "The church office may keep these details and contact me.")}
 <p class="sv-priv">Kept privately for the church office. <a href="privacy.html">Privacy</a></p>"""
    pay = lambda k, v: f'<div><dt>{k}</dt><dd><b>{v}</b><button type="button" data-copy="{v}" hidden>Copy<span class="sr-only"> {k.lower()} {v}</span></button></dd></div>'
    again = [("22 July 2023", "Injili kwa Streets", "A mission of cooking, games and the gospel for people who live on the streets.", "", ""),
             ("20 April 2024", "Homecoming", "A day back at the church, in the Multi‑purpose Hall.", "7dB3TQ5fYdY", "home"),
             ("12 April 2025", "Together at Egerton Castle", "Former students gathered on the castle lawns.", "IcKYm5Ll1Nw", "castle"),
             ("Film, July 2025", "A day with the elderly", "Former students cooked, sat down and talked with older people in Makuti, Nakuru East.", "4BerLoBzask", "makuti"),
             ("Film, March 2026", "Giving back", "The newest film of former students serving their own town.", "ATi0uOxfvSs", "giving")]
    back_row = "".join('<li>' + (f'<a href="https://www.youtube.com/watch?v={v}" {EXT}><img src="{D}f-{n}-640.webp" width="640" height="360" alt="" loading="lazy" decoding="async">' if v else "<div>") + f'<time>{t}</time><h3>{h}</h3><p>{p}</p>' + (f'<span>Watch the film<span class="sr-only"> on YouTube</span></span></a>' if v else "</div>") + '</li>' for t, h, p, v, n in again)
    return f"""<div class="sv up up-cod cd">
<section class="cd-open" aria-labelledby="h"><figure>{pic("walk", "A football team in yellow numbered shirts walks along a red carpet towards the platform at LCC Nakuru, seen from behind", 1900, 1267, 900, "100vw", eager=True)}</figure>
 <div class="cd-name"><h1 id="h">Child of Destiny</h1><div><p>Every child on this carpet has a number on their back and a church behind them.</p><p class="cd-act"><a class="cd-b" href="#support">Support a child’s future</a><a class="cd-l" href="#day">See the day they won</a></p></div></div></section>

<section class="cd-story" aria-labelledby="s"><div class="cd-say"><h2 id="s">It began with two hundred children.</h2>
  <p class="cd-lead">In December 2003 the We Care Programme at LCC, in partnership with Compassion International Kenya, opened its doors to them. There were three workers and a management team of seven.</p>
  <p>The church has walked with children from low‑income homes ever since: in class and in hospital, on the pitch and in prayer, and on into adult life.</p></div>
 <ol class="cd-kit"><li>{shirt("200")}<p><b>200</b> children in the first intake, December 2003</p></li><li>{shirt("500", True)}<p><b>500 and more</b> children served directly as the project grew</p></li><li>{shirt("2,500", True)}<p><b>2,500 and more</b> people reached, with caregivers, brothers and sisters</p></li></ol>
 <p class="cd-src">Figures from the church’s own account of the programme since 2003, which also puts the total invested in children at over KSh 200 million.</p></section>

<section class="cd-why" aria-label="Verse, vision and mission"><blockquote><p>Before I formed thee in the belly I knew thee.</p><cite>Jeremiah 1:5, KJV</cite></blockquote>
 <div class="cd-aim"><div><h2>Our vision</h2><p>To be the leading center of modeling holistic development of children and youth to the glory of God.</p></div>
 <div><h2>Our mission</h2><p>To nurture, reconcile and equip less fortunate children, give them hope, develop their lives holistically, and release them into the community as resourceful and fulfilled Christian adults, to the glory of God.</p></div></div>
 <ul aria-label="Core values">{"".join(f"<li>{v}</li>" for v in values)}</ul></section>

<section class="cd-do" aria-labelledby="d"><h2 id="d">Four ways we help a child grow</h2>
 <article class="cd-learn"><h3>Learning</h3><p>Support from the first day of school to the last, in class and out of it.</p><ol><li>Entry level</li><li>Primary</li><li>Secondary</li><li>College</li><li>University</li></ol></article>
 <article class="cd-faith"><figure>{pic("hands", "Hands clasped in prayer, with a yellow band on the wrist", 800, 624, 0, "")}</figure><h3>Faith</h3><ul><li>Discipleship camps</li><li>Vacation Bible School</li><li>A Bible of their own</li><li>Bible trivia</li></ul></article>
 <article class="cd-health"><h3>Health</h3><ul><li>Hospital bills</li><li>Health screenings</li><li>Health talks</li></ul></article>
 <article class="cd-talent"><figure>{pic("boots", "Football boots and green and yellow socks crossing a red carpet", 1944, 430, 900, "100vw")}</figure><div><h3>Talent</h3><p>Football, volleyball, athletics, music, drama and computers. A gift gets time, a teacher and somewhere to be seen.</p></div></article></section>

<section class="cd-day" id="day" aria-labelledby="l"><header><h2 id="l">The day they brought the cups to church</h2><p>In August 2018 the church celebrated its football and volleyball teams.</p></header>
 <div class="cd-lens" data-lens><ol tabindex="0" aria-label="Photographs from the day">{slides}</ol></div>
 <p class="cd-from">Photographs: <a href="{POST}" {EXT}>Deliverance Church LCC on Facebook, 19 August 2018</a></p></section>

<section class="cd-tell" aria-labelledby="t"><h2 id="t">Three of them, in their own words</h2>
 <figure class="video cd-film"><div class="frame"><img src="{D}film-three-1280.webp" width="1280" height="326" alt="Three former students speaking to the camera" loading="lazy" decoding="async"><button class="play" type="button" data-yt="ZmTuY29YKFM" aria-label="Play the film: Derrick, Colleta and Sylvia, 4 minutes"></button></div></figure>
 <ul><li><h3>Derrick</h3><p>A scholarship opened the way to Maseno University and a degree in animal science. It came with a laptop for the assignments and a desktop, which grew into a small film shop that helped to pay the bills.</p></li>
 <li><h3>Colleta</h3><p>She found football in Class Three. It took her to secondary school on a scholarship, then to three project titles in a row. By the time of this film she was playing in the national women’s premier league.</p></li>
 <li><h3>Sylvia</h3><p>She was too afraid to act in Form One. In Form Two she stepped on stage and was named best actress. Since then she has written scripts and been assistant director on a feature film.</p></li></ul>
 <p class="cd-from">From the <a href="{ALUMNI}" {EXT}>former students’ own YouTube channel</a>. The film is 4 minutes long.</p></section>

<section class="cd-back" aria-labelledby="b"><h2 id="b">They grow up, and they come back.</h2><ol>{back_row}</ol></section>

<section class="cd-give" id="support" aria-labelledby="g"><div class="cd-pay"><h2 id="g">Put a child on the team</h2><p class="cd-lead">Gifts for children go through LCC WeCare Welfare by M‑Pesa.</p>
 <dl>{pay("Business number", welfare[0])}{pay("Account number", welfare[1])}</dl>
 <ol><li>Open M‑Pesa and choose Lipa na M‑Pesa, then Pay Bill.</li><li>Enter the business number, then the account number.</li><li>Enter the amount. Check the name M‑Pesa shows before you enter your PIN.</li></ol>
 <p>This number is for welfare only. Tithes and offerings are on the <a href="give.html">Give page</a>, and so are the <a href="give.html#child-of-destiny">Community Outreach giving details</a>. For any other way to give, call <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p><p class="sr-only" role="status" data-copied></p></div>
 <div class="cd-ask"><h2 id="q">Or give your time</h2><p>Coach a team. Give a health talk. Bring exercise books. Pray for the children and the people who teach them. Tell us, and the office will call you.</p>{form("support", "q", fields, "Send to the church office")}</div></section>

<section class="cd-safe" aria-label="How we protect children"><p><b>Children come first.</b> We do not publish a child’s name, school or private story. Anyone who serves with children meets the church first. If you are in a photograph here and would like it removed, <a href="contact.html#message">tell us</a> and we will take it down.</p>
 <ul aria-label="Follow the work"><li><a href="{e(SO['facebook'])}" {EXT}>LCC on Facebook {GO}</a></li><li><a href="{ALUMNI}" {EXT}>Former students on YouTube {GO}</a></li><li><a href="{e(SO['instagram'])}" {EXT}>LCC on Instagram {GO}</a></li></ul></section>

<section class="cd-end" aria-labelledby="z"><figure>{pic("blue", "", 1900, 1267, 900, "100vw", pos="50% 62%")}</figure><div><h2 id="z">They are still walking.<br>Walk with them.</h2><p class="cd-act"><a class="cd-b" href="#support">Support a child’s future</a><a class="cd-l" href="visit.html">Visit LCC on a Sunday</a></p></div></section>
{back("child-of-destiny.html")}
</div>"""
