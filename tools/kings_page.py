"""Kings Crest Academy: the school bus pulls in, the day it arrived, school life on film, and a ticket to ask with.

Facts, sources, permissions and open questions: design-research/kings-crest/RESEARCH.md. Styles: assets/css/kings.css. Behaviour: assets/js/kings.js.
"""
import html
from family_pages import ask_form

e = lambda s: html.escape(str(s), quote=True)
CSS = '\n<link rel="stylesheet" href="assets/css/kings.css">'
JS = '\n<script src="assets/js/kings.js" defer></script>'
D = "assets/img/kings/"
R = {"front": 1.501, "crowd": 1.501, "wheel": 1.501, "side": 1.501, "prayer": 1.249}


def pic(n, alt, sizes, pos="50% 50%"):
    return (f'<img src="{D}{n}-1600.webp" srcset="{D}{n}-800.webp 800w, {D}{n}-1600.webp 1600w" sizes="{sizes}" width="1600" height="{round(1600 / R[n])}" alt="{e(alt)}" '
            f'style="object-position:{pos}" loading="lazy" decoding="async">')


# Drawn emblems for the four films: an open newspaper, a beaded collar, two rings that make an 8, a day in two colours.
ART = {
    "news": '<g fill="none" stroke="currentColor" stroke-width="7"><path d="M30 30h140v140H30zM100 30v140"/><path d="M44 52h42M44 72h42M44 92h42M44 112h42M44 132h42M114 100h42M114 120h42M114 140h42"/></g><path d="M114 46h42v38h-42z" fill="#fff"/>',
    "cult": "".join(f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="{c}" stroke-width="11" stroke-dasharray="{d} 5"/>' for r, c, d in ((82, "currentColor", 14), (64, "#E4324A", 10), (46, "#FFC800", 8), (28, "currentColor", 6))),
    "eight": '<g fill="none" stroke-width="22"><circle cx="100" cy="62" r="34" stroke="currentColor"/><circle cx="100" cy="134" r="42" stroke="#fff"/></g>',
    "red": '<path d="M20 98a80 80 0 0 1 160 0z" fill="#C8102E"/><path d="M20 106a80 80 0 0 0 160 0z" fill="#fff" stroke="currentColor" stroke-width="5"/>',
}
FILMS = [
    ("news", "CdayJsm423s", "2021", "News in class", "Learners read the day’s newspaper together when the school joined the Newspapers in Education programme. KTN News came to see it."),
    ("cult", "0_Os9-GUyVs", "2022", "Cultural Day", "Children came in the dress of Kenya’s communities. They danced, and they cooked."),
    ("eight", "sAXtYzpC_s0", "2022", "Class 8 thanksgiving", "Class 8 learners gave thanks at LCC together with Kariba Primary and Umoja Primary."),
    ("red", "IOYFUlFWliU", "2023", "Red and white day", "For Valentine’s Day the school dressed in red and white and danced in the yard."),
]
ASK = [("Which class?", "Which class is open for my child?"), ("How to join?", "How do I apply, and what should I bring?"), ("What does it cost?", "What are the fees for a term?"), ("Where does the bus go?", "Does the school bus come near our home?")]


def academy(C):
    CT = C["contact"]
    tel, num = e(CT["phone_intl"]), e(CT["phone"])
    films = "".join(
        f'<li class="kc-{k}"><b class="kc-x">{y}</b><div class="frame"><svg viewBox="0 0 200 200" aria-hidden="true">{ART[k]}</svg><button class="play" type="button" data-yt="{v}" aria-label="Play the film: {e(t)}, {y}"><i aria-hidden="true"></i><span>Play</span></button></div>'
        f'<div><h3 class="kc-x">{t}</h3><p>{d}</p></div></li>' for k, v, y, t, d in FILMS)
    asks = "".join(f'<li><button class="kc-x" type="button" data-kc="{e(q)}" aria-pressed="false">{t}</button></li>' for t, q in ASK)
    form = ask_form(["academy"], "kc-a", "Send my question", ("parent", "other"), note="Please leave out your child’s name for now.")
    return f"""<div class="sv kc">
<section class="kc-hero" aria-labelledby="h"><div class="kc-name"><h1 class="kc-x" id="h">Kings <br>Crest <br><span>Academy</span></h1><p>The school of Deliverance Church Nakuru.</p><p class="sv-act"><a class="kc-btn" href="#ask">Ask about a place</a><a class="kc-lnk" href="#life">See school life</a></p></div><i class="kc-road" aria-hidden="true"></i>
<img class="kc-bus" src="{D}bus-855.webp" srcset="{D}bus-520.webp 520w, {D}bus-855.webp 855w" sizes="(max-width:760px) 92vw, 52vw" width="855" height="905" alt="The academy’s yellow school bus" fetchpriority="high" decoding="async"></section>
<section class="kc-word" aria-label="About the school"><figure>{pic("wheel", "Rev. Elijah Mwangi sits at the wheel of the new school bus outside Life Celebration Centre", "(max-width:760px) 100vw, 64vw", "30% 50%")}</figure><div data-in><blockquote><p>“Our school is part of the ministry God has entrusted to us.”</p><cite>LCC’s message to the church, August 2026</cite></blockquote><p>Kings Crest Academy is the school of Life Celebration Centre, Deliverance Church Nakuru. Church and school share one family and one faith.</p></div></section>
<section class="kc-day" aria-labelledby="d"><header><h2 class="kc-x" id="d">The day the bus arrived</h2><p>On 23 August 2026 our Lead Pastor, Rev. Elijah Mwangi, prayed over the academy’s new school bus and dedicated it to God’s service.</p></header>
<ul class="kc-win" tabindex="0" aria-label="Photographs of the bus dedication"><li>{pic("crowd", "Church members stand around the new school bus while the pastor prays", "(max-width:760px) 82vw, 38vw", "62% 40%")}</li><li>{pic("prayer", "Rev. Elijah Mwangi prays with open arms in front of the bus", "(max-width:760px) 62vw, 23vw", "38% 60%")}</li><li>{pic("side", "The name King’s Crest Academy of Deliverance Church Nakuru LCC is painted on the side of the bus", "(max-width:760px) 82vw, 34vw", "62% 50%")}</li></ul><i class="kc-stripe" aria-hidden="true"></i></section>
<section class="kc-life" id="life" aria-labelledby="l"><header><h2 class="kc-x" id="l">School life, on film</h2><p>Four days worth watching. The films carry the name King’s Academy of Deliverance Church, Nakuru.</p></header><ul>{films}</ul></section>
<section class="kc-ask" id="ask" aria-labelledby="kc-a"><div class="kc-q"><h2 id="kc-a">What would you like to know?</h2><ul>{asks}</ul></div><div class="kc-tk"><div class="kc-stub"><p class="kc-x">Ask about a place</p><p>The church office passes your question to the school and makes sure somebody answers.</p><p>Or call<br><a href="tel:{tel}">{num}</a></p></div>{form}</div></section>
<section class="kc-end" aria-labelledby="z"><div><h2 class="kc-x" id="z">Come and see us</h2><p>Start at the church office on General Kariba Street, Freehold, and we will take it from there.</p><p class="sv-act"><a class="kc-btn" href="visit.html">Get directions</a><a class="kc-lnk" href="tel:{tel}">Call {num}</a></p></div><i class="kc-road" aria-hidden="true"></i><img src="{D}bus-520.webp" width="520" height="550" alt="" loading="lazy" decoding="async"></section>
</div>"""
