"""Truth TV: the page is painted like the station's own studio wall, and its programmes are cut like television."""
import math, html
e = lambda s: html.escape(str(s), quote=True)
YT = "https://www.youtube.com/"
CH = YT + "channel/UCjGiHZ6e-NK0b-oPTzij70g"
EXT = 'rel="noopener" target="_blank"'
CSS = '<link rel="stylesheet" href="assets/css/truth.css">'
JS = '<script src="assets/js/truth.js" defer></script>'

# key, alt text of the first frame, episodes: (YouTube id, words, date, minutes). All read from the films' own pages, 29 December 2026.
SHOW = {
    "Morning Uplift": ("uplift", "A presenter in glasses smiles at the camera in front of the painted studio wall", [
        ("6zP1oSpXjYM", "With Abbie Kabita", "7 June 2026", 12), ("QZEglYqGMmU", "With Mercy Protas", "22 January 2025", 76), ("oA8-yHSoHbo", "Influence of Music on Christian Youth Culture", "20 December 2024", 53)]),
    "Turning Point": ("turning", "Rev. Elijah Mwangi teaches with both arms stretched wide", [
        ("kiD-3bGNhq0", "With Rev. Elijah Mwangi", "4 March 2026", 44)]),
    "Marriage Unscripted": ("marriage", "A guest laughs in the middle of a conversation", [
        ("9O8U_RtTn_k", "With Wairimu Gashoya", "2 August 2026", 64), ("NgZi0KKzXgU", "In-Laws into a Relationship", "26 July 2026", 59), ("D0qdfjeRew4", "Submission", "28 June 2026", 68)]),
    "Women of Faith": ("woman", "A woman in a white hat laughs into the microphone", [
        ("uf2oz7V5dg0", "With Pastor Ruth Odhiambo", "26 September 2026", 59), ("H3CrtsKISSM", "With Pastor Ruth Odhiambo", "12 September 2026", 57), ("PWiS-N486T4", "With Pastor Ruth Odhiambo", "8 August 2026", 18)]),
    "Raise Your Game": ("game", "A young man in a straw hat and green cloth speaks on the conference stage", [
        ("2FgMcrWufH0", "Conference opening", "7 December 2026", 129)]),
}
# each programme gets one sign, cut from the shapes on the studio wall
SIGN = {
    "uplift": '<path d="M0 200a100 100 0 0 1 200 0z" fill="var(--b)"/><path d="M100 78V20M30 108-10 66M170 108l40-42" stroke="var(--b)" stroke-width="13"/>',
    "turning": '<path d="M100-8 208 100 100 208-8 100z" fill="var(--b)"/><path d="M100 46 154 100 100 154" fill="none" stroke="var(--a)" stroke-width="15"/>',
    "marriage": '<g fill="none" stroke="var(--b)" stroke-width="21"><circle cx="66" cy="100" r="66"/><circle cx="148" cy="100" r="66"/></g>',
    "woman": '<circle cx="100" cy="100" r="104" fill="none" stroke="var(--b)" stroke-width="13"/><circle cx="100" cy="100" r="66" fill="var(--b)"/>',
    "game": '<path d="M0 200 34 128 68 200zM68 200l34-120 34 120zM136 200l34-190 34 190z" fill="var(--b)"/>',
}
DISCS = [  # recorded conferences: image, name, year, playlist
    ("c-game26", "Raise Your Game", "2026", "PLH5fHQU3F1pk"), ("c-rhema25", "Rhema Feast", "2025", "PLFUJn4hlg6LuukN1gvhW5KsJp8CsHogfB"),
    ("c-impact25", "Impact Conference", "2025", "PLFUJn4hlg6LvVommafdKD8Pe-Td-FYMG2"), ("c-game23", "Raise Your Game", "2023", "PLFUJn4hlg6Lv9GRNGFXPBITqGtrfrJl6Y"),
    ("c-eagles23", "National Eagles’ Conference", "2023", "PLFUJn4hlg6LsOyGVQAhrgwp7SqvfVsA7v")]


def frame(n, alt="", eager=False, cls="", sizes="100vw"):
    return (f'<img{f""" class="{cls}" """ if cls else ""} src="assets/img/tv/{n}-1280.webp" srcset="assets/img/tv/{n}-640.webp 640w, assets/img/tv/{n}-1280.webp 1280w" sizes="{sizes}" alt="{e(alt)}" width="1280" height="720" '
            + ('fetchpriority="high"' if eager else 'loading="lazy"') + ' decoding="async">')


def mins(m):
    return f"{m} min" if m < 60 else f"{m // 60} hr {m % 60} min"


# the tuning dial: the marks rise like a signal where the needle stops, over the Paybill number
TICKS = "".join(f'<path d="M{x} 0v{(26 if i % 10 == 0 else 17 if i % 5 == 0 else 10) + 34 * math.exp(-((x - 906) / 74) ** 2):.1f}"/>' for i, x in enumerate(range(6, 1440, 12)))


def render(C, img, GO):
    P = C["truth_tv"]
    n, a = e(C["giving_partner"]["mpesa_paybill"]), e(C["giving_partner"]["mpesa_account"])
    tabs = shows = ""
    for i, p in enumerate(P):
        k, alt, eps = SHOW[p["name"]]
        tabs += (f'<a class="tt-{k}" href="#tv-{k}"><span class="tt-mon">{frame(k + "1", sizes="(max-width:760px) 38vw, 20vw")}</span><b>{e(p["name"])}</b></a>')
        rest = "".join(f'<li><a href="{YT}watch?v={v}" {EXT}><b>{e(t)}</b><span>{d}<i>{mins(m)}</i></span></a></li>' for v, t, d, m in eps)
        more = f'<a class="tt-all" href="{YT}playlist?list={p["list"]}" {EXT}>All episodes<span class="sr-only"> of {e(p["name"])} on YouTube</span> {GO}</a>' if p.get("list") else ""
        shows += f"""<div class="tt-show tt-{k}" id="tv-{k}" aria-labelledby="t-{k}">
<div class="video tt-screen"><div class="frame">{frame(k + "1", alt, cls="on", sizes="(max-width:760px) 100vw, 68vw")}{frame(k + "2", sizes="(max-width:760px) 100vw, 68vw")}{frame(k + "3", sizes="(max-width:760px) 100vw, 68vw")}<button class="play" type="button" data-yt="{eps[0][0]}" aria-label="Play video: {e(p["name"])}, {e(eps[0][2])}"></button></div></div>
<div class="tt-say"><svg class="tt-sign" viewBox="-14 -14 236 236" aria-hidden="true">{SIGN[k]}</svg><h3 id="t-{k}">{e(p["name"])}</h3><p class="tt-with">{e(p["with"])}</p><p>{e(p["line"])}</p><ul>{rest}</ul>{more}</div></div>"""
    discs = "".join(f'<li><a href="{YT}playlist?list={l}" {EXT}><img src="assets/img/tv/{n}-640.webp" alt="" width="640" height="640" loading="lazy" decoding="async"><b>{e(t)}</b><span>{y}</span></a></li>' for n, t, y, l in DISCS)
    return f"""<div class="sv sv-tv tt">
<section class="tt-open" aria-labelledby="h">
<figure>{frame("turning1", "Rev. Elijah Mwangi in the Truth TV studio, arms stretched wide in front of a wall painted with circles", True)}</figure>
<svg class="tt-wall" viewBox="0 0 1440 760" preserveAspectRatio="xMinYMid slice" aria-hidden="true"><circle cx="118" cy="96" r="190" fill="#EF8F4E"/><circle cx="118" cy="96" r="226" fill="none" stroke="#7C8AE0" stroke-width="22"/><circle cx="560" cy="150" r="46" fill="none" stroke="#fff" stroke-width="17"/><circle cx="640" cy="300" r="20" fill="#EF8F4E"/><g stroke="#2E3788" stroke-width="7"><path d="M330 760 610 330M372 760 650 332"/></g><path d="M40 420l16 30H24zM40 462l16 30H24zM40 504l16 30H24zM40 546l16 30H24z" fill="#fff" class="tt-tri"/></svg>
<svg class="tt-wall tt-up" viewBox="0 0 390 420" preserveAspectRatio="xMinYMin slice" aria-hidden="true"><circle cx="24" cy="122" r="118" fill="#EF8F4E"/><circle cx="24" cy="122" r="142" fill="none" stroke="#7C8AE0" stroke-width="14"/><circle cx="330" cy="226" r="26" fill="none" stroke="#fff" stroke-width="11"/><circle cx="292" cy="176" r="9" fill="#EF8F4E"/><g stroke="#2E3788" stroke-width="5"><path d="M236 420 390 192M264 420 390 234"/></g></svg>
<div class="tt-title"><h1 id="h">Truth TV</h1><p>Make the truth of the cross known.</p><p class="tt-act"><a class="btn tt-b" href="#programmes">Choose a programme</a><a class="tt-l" href="{CH}" {EXT}>Truth TV on YouTube</a></p></div>
</section>
<section class="tt-desk" id="programmes" aria-labelledby="p"><div class="tt-head"><h2 id="p">What would you like to watch?</h2></div>
<div class="tt-mix"><nav class="tt-tabs" aria-label="Truth TV programmes">{tabs}</nav><div class="tt-shows">{shows}</div></div></section>
<section class="tt-crew" aria-labelledby="c"><figure>{img("g-crew", "An LCC camera operator and a colleague with a headset film an outdoor outreach", "(max-width:760px) 92vw, 46vw", pos="40% 30%")}</figure><svg viewBox="0 0 700 700" aria-hidden="true"><circle cx="350" cy="350" r="330" fill="none" stroke="#17171F" stroke-width="34"/><circle cx="640" cy="92" r="52" fill="#EF8F4E"/><path d="M36 520l92 92-92 92-92-92z" fill="#17171F"/></svg>
<div><h2 id="c">Someone from church is holding the camera.</h2><p class="tt-lead">Truth TV shares God’s grace through broadcast media, from the studio wall you see here to services and outreaches in the open air.</p><blockquote>“And ye shall know the truth, and the truth shall make you free.” <cite>John 8:32, KJV</cite></blockquote><a class="tt-l" href="https://live.lcc.germaineinstitute.ac.ke/">Sunday services from LCC</a></div></section>
<section class="tt-give" id="keep-on-air" aria-labelledby="g"><svg class="tt-dial" viewBox="0 0 1440 84" preserveAspectRatio="xMidYMin slice" aria-hidden="true"><g stroke="#17171F" stroke-width="2.5">{TICKS}</g><path class="tt-pin" d="M906 0v84" stroke="#D4141F" stroke-width="6"/></svg>
<div class="tt-ask"><h2 id="g">Keep Truth TV <span>on air</span></h2><p>When you give, you stand with the people behind the camera and help sustain Truth TV’s television and broadcasting work.</p></div>
<div class="tt-pay"><div class="tt-num"><span><i>Partner with us through</i> <b>M-Pesa Paybill</b></span><strong>{n}</strong><button type="button" data-tcopy="{n}" data-ok="Paybill copied">Copy Paybill</button></div><div class="tt-acc"><span>Account number</span><strong>{a}</strong><button type="button" data-tcopy="{a}" data-ok="Account number copied">Copy account number</button></div><span class="sr-only" role="status"></span></div></section>
<section class="tt-conf" aria-labelledby="f"><h2 id="f">Conferences, kept on film</h2><ul tabindex="0" aria-label="Recorded conferences">{discs}</ul></section>
<section class="tt-out" aria-labelledby="o"><h2 id="o">Stay tuned in</h2><div class="tt-on"><h3>Online, any time</h3><ul><li><a href="{CH}" {EXT}>YouTube <span>Truth TV Kenya</span></a></li><li><a href="https://www.facebook.com/truthtvkenya" {EXT}>Facebook <span>truthtvkenya</span></a></li><li><a href="https://www.instagram.com/truthtvkenya/" {EXT}>Instagram <span>@truthtvkenya</span></a></li><li><a href="tel:+254722487121">Call Truth TV <span>0722 487 121</span></a></li></ul></div>
<div class="tt-air"><h3>On television</h3><p class="tt-nets"><b>SIGnet</b> <b>StarTimes</b> <b>GOtv</b></p><p>Look for Truth TV on your set. Programme times change, so call the station on <a href="tel:+254722487121">0722 487 121</a> for today’s line-up.</p><p class="tt-lead">Church members and friends keep Truth TV on air.</p><p>To support the station, share a story or ask about a programme, call the Truth TV number or <a href="contact.html#message">write to the church</a>.</p></div></section>
</div>"""
