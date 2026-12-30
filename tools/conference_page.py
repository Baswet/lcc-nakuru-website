"""Cutting Edge Conference 2027. One idea: a clean diagonal cut, as in the conference's own logo, runs through every section.

Facts, names and portraits come from the conference's own site (cuttingedgeconference.co.ke) and data/content.json. Record: research/conference/RECORD.md
"""
import datetime
import html

e = lambda s: html.escape(str(s), quote=True)
CSS = '\n<link rel="stylesheet" href="assets/css/conference.css">'
EXT = 'rel="noopener" target="_blank"'
# official portraits, matched to the names on the conference's speakers page
GUESTS = [("Bishop Steve Kamau", "USA", "steve-kamau", 771, 1001), ("Bishop Darnell Williams", "USA", "darnell-williams", 900, 955), ("Rev. George Macharia", "Kenya", "george-macharia", 864, 961)]
# the 2026 films, in the order they happened
AGAIN = [("Day 3", [("Session 1", "628ibWuqK_s"), ("Session 2", "DG72JnhcCkM"), ("Session 3", "gyi3RTLNO-s")]), ("Day 4", [("Session 2", "5uGdOfLn0gw"), ("Session 3", "qAgs0VqDNuc"), ("Session 4", "Ulq8Lgy2EEo")]), ("Day 5", [("Session 1", "wqtcWhcuyZ4"), ("Session 3", "WV2eA46Ie68")]), ("Day 6", [("Sunday service", "GOjZxrPfljE")])]


def cut(a, b):
    """The title, sliced once and moved along the cut. The second copy is decoration."""
    w = f"<span>{a}</span><span>{b}</span>"
    return f'<span class="ce-cut"><span class="ce-a">{w}</span><span class="ce-b" aria-hidden="true">{w}</span></span>'


def render(C, start, films):
    c = C["conference"]
    names = {s["name"] for s in c["speakers"]}
    assert names == {"Rev. Elijah Mwangi", *(g[0] for g in GUESTS)}, "speakers changed: update GUESTS"
    pr = c["programme"]
    days = "".join(f'<li style="--i:{i}"><b>{d.day}</b><small>{d:%B}</small><div><h3>{d:%A}</h3><p>{e((pr[0] if i == 0 else pr[2] if i == 5 else pr[1])["what"])}</p><p class="ce-h">{e((pr[0] if i == 0 else pr[2] if i == 5 else pr[1])["time"])}</p></div></li>' for i, d in ((i, start + datetime.timedelta(days=i)) for i in range(6)))
    guests = "".join(f'<li><div class="ce-p"><img src="assets/img/ce/{s}-{w}.webp" srcset="assets/img/ce/{s}-480.webp 480w, assets/img/ce/{s}-{w}.webp {w}w" sizes="(max-width:760px) 60vw, 26vw" width="{w}" height="{h}" alt="{e(n)} speaking at the conference" loading="lazy" decoding="async"></div><h3>{e(n)}</h3><p>{f}</p></li>'.replace(' speaking at the conference"', '"') for n, f, s, w, h in GUESTS)
    again = "".join(f'<li><b>{d}</b>{"".join(f"""<a href="https://www.youtube.com/watch?v={v}" {EXT}>{t}<span class="sr-only">, {d} of the 2026 conference, on YouTube</span></a>""" for t, v in x)}</li>' for d, x in AGAIN)
    R = f'href="{e(c["register"])}" {EXT}'
    return f"""<div class="sv ce">
<section class="ce-hero" aria-labelledby="h"><figure><img src="assets/img/events/conference-hall-1536.webp" srcset="assets/img/events/conference-hall-900.webp 900w, assets/img/events/conference-hall-1536.webp 1536w" sizes="(max-width:760px) 130vw, 78vw" width="1536" height="1024" alt="The church hall full of delegates at the first Cutting Edge Conference in 2018" fetchpriority="high"></figure><i class="ce-blade" aria-hidden="true"></i>
 <div class="ce-t"><h1 id="h">{cut("Cutting", "Edge")}<em>Conference 2027</em></h1><p class="ce-theme">{e(c["theme"])}<small>{e(c["anchor"])}</small></p><p class="sv-act"><a class="btn ce-go" {R}>Register now<span class="sr-only"> on the official conference site</span></a><a class="sv-go" href="#days">See the six days</a></p></div></section>
<section class="ce-when" aria-label="Date, place and countdown"><p class="ce-date">{e(c["dates"])}</p><p>Deliverance Church Nakuru (LCC), Freehold, along General Kariba Street. <a href="contact.html">Get directions</a></p>
 <div class="ce-count" data-countdown="2027-03-30T09:00:00+03:00" role="timer" aria-label="Time until the conference opens"><div><b data-cd="d">--</b><small>days</small></div><div><b data-cd="h">--</b><small>hours</small></div><div><b data-cd="m">--</b><small>minutes</small></div><div><b data-cd="s">--</b><small>seconds</small></div></div></section>
<section class="ce-who" aria-labelledby="w"><h2 id="w">Voices to sharpen you</h2><ul>{guests}</ul></section>
<section class="ce-host" aria-labelledby="c"><figure><img src="assets/img/ce/convener-1500.webp" srcset="assets/img/ce/convener-700.webp 700w, assets/img/ce/convener-1500.webp 1500w" sizes="(max-width:760px) 100vw, 60vw" width="1500" height="1000" alt="Rev. Elijah Mwangi teaching at the lectern during the conference" loading="lazy" decoding="async"></figure><div><h2 id="c">Rev. Elijah Mwangi</h2><p class="ce-role">Convener and Lead Pastor of LCC</p><p>Every year the LCC family hosts this conference with one goal, taken from Ephesians 4:12: to equip the saints for the work of the ministry.</p></div></section>
<section class="ce-days" id="days" aria-labelledby="d"><h2 id="d">Six days in Nakuru</h2><ol>{days}</ol><p class="ce-h">Times are the published opening sessions. For updates, see the <a href="{e(c["site"])}program/" {EXT}>official programme</a>.</p></section>
<section class="ce-join" aria-labelledby="j"><h2 id="j">Two ways to come</h2>
 <div class="ce-pass"><article><h3>Day delegate</h3><p>Join us each day and go home in the evening.</p><ul><li>All sessions and workshops</li><li>Lunch</li></ul><a class="btn" {R}>Register for the day</a></article><article><h3>Boarding delegate</h3><p>Stay with us for the whole conference.</p><ul><li>All sessions and workshops</li><li>Bed and breakfast</li><li>Lunch</li></ul><a class="btn" {R}>Register to board</a></article></div>
 <p class="ce-more">You can also <a href="{e(c["volunteer"])}" {EXT}>volunteer</a> or <a href="{e(c["partner"])}" {EXT}>partner with the conference</a>. Every form is on the official conference site.</p></section>
<section class="ce-past" aria-labelledby="p"><div class="ce-shots" aria-hidden="false"><img src="assets/img/events/conference-prayer-900.webp" width="900" height="600" alt="A pastor prays with delegates at the front of the hall in 2018" loading="lazy" decoding="async"><img src="assets/img/events/conference-notes-900.webp" width="900" height="1125" alt="Delegates write notes during a session in 2018" loading="lazy" decoding="async"></div>
 <div class="ce-pt"><h2 id="p">Since 2018</h2><p>{e(c["edition_note"])}</p><h3>Watch 2026 again</h3><ul class="ce-again">{again}</ul></div>
 <div class="ce-films">{films}</div>
 <details class="ce-all"><summary>Speakers over the years</summary><p>{e(" · ".join(c["all_speakers"]))}</p></details></section>
<section class="ce-ask" aria-labelledby="q"><h2 id="q">Ask the conference team</h2><p><a href="mailto:{e(c["email"])}">{e(c["email"])}</a><a href="tel:+254722864864">0722 864 864</a></p></section>
</div>"""
