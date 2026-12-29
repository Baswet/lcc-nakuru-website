"""Rites of Passage as it is live today. The Coming of Age redesign (tools/rites_page.py) stays on this computer until
LCC confirms that guardians agreed to the graduation photographs and film. To publish it, change the import in more_pages.py.
"""
import html
from departments_page import img, field, GO
from family_pages import crumbs, ask_form, choose, consent

e = lambda s: html.escape(str(s), quote=True)
YT = "https://www.youtube.com/"
EXT = 'rel="noopener" target="_blank"'


def portal():
    col = ["#060555", "#18246B", "#24338A", "#A31223", "#CC1B2D", "#EE283B", "#FFC94D", "#FFE9BF", "#FFFFFF"]
    d = ""
    for i, c in enumerate(col):
        w, top = 720 - i * 78, 20 + i * 76
        x, r = 360 - w / 2, w / 2
        d += f'<path style="--i:{i}" d="M{x:.0f} 900V{top + r * .62:.0f}{f"A{r:.0f} {r * .62:.0f} 0 0 1 {x + w:.0f} {top + r * .62:.0f}" if i % 2 == 0 else f"L360 {top}L{x + w:.0f} {top + r * .62:.0f}"}V900z" fill="{c}"/>'
    return f'<svg class="rp-door" viewBox="0 0 720 900" aria-hidden="true">{d}<path d="M312 900 348 760h24l36 140z" fill="#CC1B2D"/></svg>'


def rites(C):
    CT = C["contact"]
    steps = [("Growth", "A boy learns that change is not something to hide from."), ("Responsibility", "Somebody trusts him with something, and he carries it."), ("Discipline", "He practises saying yes and no, and meaning both."), ("Purpose", "He begins to ask what God made him for.")]
    doors = "".join(f'<li style="--n:{i}"><i aria-hidden="true"></i><div><h3>{a}</h3><p>{b}</p></div></li>' for i, (a, b) in enumerate(steps))
    return f"""<div class="sv sv-rp">
<section class="rp-hero" aria-labelledby="h"><div><h1 id="h">Rites of <em>Passage</em></h1><p class="dq-lead">There is a door between boyhood and manhood. No boy should have to find it alone.</p><p class="sv-act"><a class="btn btn-clay" href="#ask">Ask about the next programme</a></p></div>{portal()}</section>
<section class="rp-what"><h2>Coming of Age</h2><div><p class="dq-lead">Coming of Age is the rite of passage programme at LCC, led by the Sons of Faith. It gives boys room to learn, build character and prepare for the responsibilities of manhood.</p><p>The 2026 programme was announced for 15 to 28 November, at the church. The next dates will be announced in church and on this site.</p></div></section>
<section class="rp-four" aria-labelledby="f" data-in><h2 id="f">Through four doors</h2><ol>{doors}</ol></section>
<section class="rp-line" data-in><p>“Give us a boy, <em>we give you a man.”</em></p><span>Sons of Faith, Coming of Age 2026</span></section>
<section class="rp-ask" id="ask" aria-labelledby="a"><div><h2 id="a">Talk to us before you decide</h2><p>Parents and guardians are welcome to ask anything: who will be with the boys, how they are cared for, what they will be taught, what it costs and what is included.</p><p>Call <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>, or write below.</p></div>{ask_form(["rites"], "a", "Send my question", ("parent", "serve", "other"), note="Please leave out the boy’s name and any health details.", email=False)}</section>
</div>"""
