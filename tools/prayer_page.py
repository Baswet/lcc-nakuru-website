"""Prayer at LCC: the prayer half of testimonies.html and the three detail pages (prayer-*.html).

Data: data/content.json -> prayer.programmes (general timetable) and prayer.events (dated announcements).
Past nights: data/event_archive.json. Evidence: research/prayer-services/REGISTER.md.
Styles: assets/css/serve.css (.py, .fg, .re, .kn). Behaviour: assets/js/serve.js, which also refreshes the
upcoming list from content.json and drops an event once it has ended, so no rebuild is needed for that.
"""
import datetime, html, json, pathlib, re, urllib.parse
import contact_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(str(s or ""), quote=True)
D = "assets/img/pray/"
GO = '<span aria-hidden="true">→</span>'
MAP = "https://www.google.com/maps/search/?api=1&query=Life+Celebration+Centre+Nakuru+Kariba+Road"
NAIROBI = datetime.timezone(datetime.timedelta(hours=3))
SIZE = {"bowed": ((800, 1900), 1.579), "cry": ((700, 1500), 1.381), "hand": ((600, 1200), .725), "clasped": ((600, 1100), .724), "lift": ((600, 1200), .709),
        "monday": ((700, 1150), 1.926), "week-kneel": ((700, 1280), 1.778), "cross-choir": ((700, 1240), 1.816),
        "poster-kesha-november-2026": ((480, 701), .9), "poster-kesha-october-2026": ((400, 540), .704), "poster-kesha-august-2026": ((480, 800), 1),
        "poster-ruach-august-2026": ((480, 780), 1)}


def img(stem, alt, sizes="100vw", eager=False, pos="", base=D):
    ws, r = SIZE[stem] if base == D else ((800, 1800), 1.84)
    return (f'<img src="{base}{stem}-{ws[-1]}.webp" srcset="{base}{stem}-{ws[0]}.webp {ws[0]}w, {base}{stem}-{ws[-1]}.webp {ws[-1]}w" sizes="{sizes}" width="{ws[-1]}" height="{round(ws[-1] / r)}" alt="{e(alt)}"'
            f'{f" style={chr(34)}object-position:{pos}{chr(34)}" if pos else ""}{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


NIGHT = lambda sizes, eager=False, pos="26% 40%": img("d-night", "People pray with open hands in the dark at a night of prayer", sizes, eager, pos, "assets/img/serve/")


# ---- records -------------------------------------------------------------
def progs(C):
    return [p for p in C["prayer"]["programmes"] if p.get("published")]


def prog(C, i):
    return next((p for p in progs(C) if p["id"] == i), None)


def clock(t):
    """'17:15' -> ('5:15', 'pm')"""
    h, m = map(int, t.split(":"))
    return f"{h % 12 or 12}:{m:02}", "am" if h < 12 else "pm"


def span(s):
    a, b = clock(s[0]), clock(s[1]) if s[1] else None
    n = "\u00a0"  # keeps "am" and "pm" beside their time
    if not b: return f"from {a[0]}{n}{a[1]}"
    return f"{a[0]}{n}{a[1]} to {b[0]}{n}{b[1]}" if a[1] != b[1] else f"{a[0]} to {b[0]}{n}{b[1]}"


def when(C, i):
    p = prog(C, i)
    return " and ".join(span(s) for s in p["sessions"]) if p else ""


def ends(ev):
    """The moment an event leaves the upcoming list (Nairobi time). A night without an end time closes at 6:00 the next morning."""
    if not ev["date"]:
        d = datetime.date.fromisoformat(ev["until"]) if ev.get("until") else datetime.date.max - datetime.timedelta(days=2)
        return datetime.datetime.combine(d, datetime.time(23, 59), NAIROBI)
    d, st, en = datetime.date.fromisoformat(ev["date"]), ev.get("start") or "", ev.get("end") or ""
    if ev.get("until"): d = datetime.date.fromisoformat(ev["until"])
    if not en: en = "06:00" if st >= "18:00" else "23:59"
    if st and en <= st and not ev.get("until"): d += datetime.timedelta(days=1)
    return datetime.datetime.combine(d, datetime.time.fromisoformat(en), NAIROBI)


def upcoming(C, now=None):
    now = now or datetime.datetime.now(NAIROBI)
    return sorted((x for x in C["prayer"]["events"] if x.get("published") and not x.get("done") and ends(x) > now), key=lambda x: (not x["date"], x["date"], x.get("start") or ""))


def finished(C):
    up = [x["id"] for x in upcoming(C)]
    return [x for x in C["prayer"]["events"] if x.get("published") and x["date"] and x["id"] not in up]


def as_event(ev):
    """One announcement, one entry: the Events page takes its prayer nights from here."""
    return dict(slug=ev["id"], title=ev["title"], start=ev["date"], end=ev.get("until") or ev["date"], time="", place=ev["venue"], summary=ev["text"], url="testimonies.html#coming-up", featured=False, category="Prayer", hide=ends(ev).isoformat())


def long_date(d, year=True):
    d = datetime.date.fromisoformat(d)
    return f"{d:%A} {d.day} {d:%B}" + (f" {d.year}" if year else "")


def ics(ev):
    a = datetime.datetime.fromisoformat(f'{ev["date"]}T{ev["start"]}:00').replace(tzinfo=NAIROBI).astimezone(datetime.timezone.utc)
    esc = lambda s: s.replace(",", "\\,")
    t = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//LCC Nakuru//Prayer//EN", "BEGIN:VEVENT", f'UID:{ev["id"]}@lcc-nakuru', f"DTSTAMP:{a:%Y%m%dT%H%M%SZ}", f"DTSTART:{a:%Y%m%dT%H%M%SZ}",
                     f'SUMMARY:{esc(ev["title"])} at LCC Nakuru', f'LOCATION:{esc(ev["venue"])}', "END:VEVENT", "END:VCALENDAR", ""])
    return "data:text/calendar;charset=utf-8," + urllib.parse.quote(t)


def card(ev):
    """Keep in step with pyCard() in assets/js/serve.js."""
    end = f' data-until="{ends(ev).isoformat()}"'
    if not ev["date"]:
        return f'<li class="py-soon"{end}><h3>{e(ev["title"])}</h3><p>{e(ev["text"])}</p></li>'
    d = datetime.date.fromisoformat(ev["date"])
    t = " ".join(clock(ev["start"])) if ev.get("start") else ""
    if ev.get("end"): t += " to " + " ".join(clock(ev["end"]))
    po = f'<figure><img src="{e(ev["poster"])}" alt="Church poster for {e(ev["title"])}, {e(long_date(ev["date"]))}" loading="lazy" decoding="async"></figure>' if ev.get("poster") else ""
    cal = f'<a class="sv-go" download="{e(ev["id"])}.ics" href="{e(ics(ev))}">Add to my calendar</a>' if ev.get("start") else ""
    return (f'<li class="py-night{"" if po else " no-po"}"{end}>{po}<div class="py-date"><p class="py-num"><time datetime="{e(ev["date"])}"><b>{d.day}</b><span>{d:%B}</span></time></p>'
            f'<p class="py-at">{d:%A}{", " + e(t) if t else ""}</p></div><div class="py-what"><h3>{e(ev["title"])}</h3>{f"""<p class="py-with">With {e(ev["with"])}</p>""" if ev.get("with") else ""}'
            f'<p>{e(ev["text"])}</p><p class="py-place">{e(ev["venue"])}</p><p class="sv-act"><a class="btn btn-clay" href="{MAP}" rel="noopener" target="_blank">Get directions</a>{cal}</p></div></li>')


def coming(C, h="Coming up"):
    up = upcoming(C)
    key = "~".join("|".join(str(x.get(k) or "") for k in ("title", "date", "start", "end", "until", "venue", "with", "text", "poster")) for x in up)
    return f"""<section class="py-next" id="coming-up" aria-labelledby="cu-h"><h2 id="cu-h">{h}</h2>
 <ul data-pray-next data-key="{e(key)}">{"".join(card(x) for x in up)}</ul>
 <p class="py-none dq-lead" data-pray-none{" hidden" if up else ""}>The weekly prayer services carry on. New nights of prayer are announced on Sundays and on <a href="{e(C["social"]["facebook"])}" rel="noopener" target="_blank">Facebook</a>.</p></section>"""


def film(vid, title, cap, start=0):
    return (f'<figure class="video"><div class="frame"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><button class="play" type="button" data-yt="{vid}" aria-label="Play video: {e(title)}"></button></div>'
            f'<figcaption><b>{e(title)}</b>{e(cap)}</figcaption></figure>')


# ---- the prayer half of Prayers & Testimonies ----------------------------
def hero():
    return f"""<section class="py-hero" aria-labelledby="py-h">{img("bowed", "People stand with their heads bowed in prayer at LCC", "100vw", True, "50% 14%")}
 <div class="py-ht"><p class="dq-k">Prayers &amp; Testimonies</p><h1 id="py-h">Pray with us</h1><p class="dq-lead">LCC prays before work on Monday, after work on Friday and, one night a month, until morning. Come and join in.</p></div>
 <nav class="py-jump" aria-label="On this page"><a href="#services">Prayer services</a><a href="#coming-up">Coming up</a><a href="#prayer">Ask us to pray</a><a href="#stories">Testimonies</a><a href="#share">Share your story</a></nav></section>"""


def services(C):
    def plane(cls, i, pic, day):
        p = prog(C, i)
        if not p: return ""
        t, m = clock(p["sessions"][0][0])
        if len(p["sessions"]) > 1:
            s = " and ".join(span(x) for x in p["sessions"])
        else:
            z = clock(p["sessions"][0][1])
            s = f"until {z[0]} {z[1]}"
        return (f'<li class="{cls}" data-prog="{i}"><a href="{p["link"]}"><span class="py-ph">{pic}</span><span class="py-tx"><span class="py-day" data-pd="{i}">{day}</span><b class="py-t" data-pt="{i}">{t}<small>{m}</small></b>'
                f'<strong>{e(p["name"])}</strong><span class="py-l">{e(p["line"])}</span><span class="py-s" data-ps="{i}">{e(s[0].upper() + s[1:])}</span><span class="sv-go">See this service {GO}</span></span></a></li>')
    also = "".join(f'<li data-prog="{p["id"]}"><a href="{e(p["link"])}"><b>{e(p["name"])}</b></a><span>{e(p["line"])}</span><small>{e(p["day"])}, {e(" and ".join(span(s) for s in p["sessions"]))}</small></li>' if p.get("link") else
                   f'<li data-prog="{p["id"]}"><b>{e(p["name"])}</b><span>{e(p["line"])}</span><small>{e(p["day"])}, {e(" and ".join(span(s) for s in p["sessions"]))}</small></li>'
                   for p in progs(C) if p["id"] not in ("fallow-ground", "ruach-elohim", "kesha"))
    return f"""<section class="py-sky" id="services" aria-labelledby="sk-h" data-in><h2 id="sk-h">Dawn, dusk and through the night</h2>
 <ul>{plane("py-dawn", "fallow-ground", img("monday", "Worship leaders stand together on the LCC stage at a Monday morning prayer service", "(max-width:760px) 100vw, 44vw"), "Every Monday")}
 {plane("py-dusk", "ruach-elohim", img("hand", "A man prays aloud with one hand raised", "(max-width:760px) 100vw, 40vw", pos="50% 18%"), "Every Friday")}
 {plane("py-dark", "kesha", NIGHT("(max-width:760px) 100vw, 44vw"), "Every month")}</ul></section>
<section class="py-also" aria-labelledby="al-h"><h2 id="al-h">Also in the week</h2><ul data-pray-also>{also}</ul></section>"""


def apart(C):
    return f"""<section class="py-apart" aria-labelledby="ap-h"><figure>{img("week-kneel", "People kneel and raise their hands on the red steps at LCC during Prayer Week, January 2026", "(max-width:760px) 100vw, 60vw")}<figcaption>Prayer Week at LCC, 9 January 2026</figcaption></figure>
 <div><h2 id="ap-h">When everything else stops</h2><p class="dq-lead">Some weeks the whole church clears its diary to pray.</p>
 <dl><div><dt>Prayer Week</dt><dd>Five days in January 2026, morning and evening, with Deliverance Church International. <a href="https://www.youtube.com/watch?v=6XncEjONG0Q" data-film="6XncEjONG0Q" data-title="Prayer Week, 9 January 2026" rel="noopener" target="_blank">Watch 9 January</a></dd></div>
 <div><dt>Prayer Summit</dt><dd>26 to 29 October 2026, with prayer and fasting. The theme was “Spiritual renewal and revival”.</dd></div>
 <div><dt>A week of fasting</dt><dd>Begun on a Monday morning in August 2025, to “revive the altar of prayer”. <a href="https://www.youtube.com/watch?v=mc6a2PLo2OM" data-film="mc6a2PLo2OM" data-title="Breaking the Fallow Ground, 11 August 2025" rel="noopener" target="_blank">Watch that morning</a></dd></div></dl></div></section>"""


def ask(C):
    f = contact_page.PRAYER.replace("<h2>Ask us to pray</h2>", '<h2 id="ask-h">What can we pray for?</h2>')
    return f"""<section class="py-ask" aria-labelledby="ask-h"><figure>{img("clasped", "A woman prays with her eyes closed and her hands clasped", "(max-width:760px) 100vw, 42vw", pos="50% 20%")}</figure>
 <div>{f}<p class="dq-small">Would you rather talk? Call <a href="tel:{e(C["contact"]["phone_intl"])}">{e(C["contact"]["phone"])}</a>.</p></div></section>"""


def top(C):
    return f'<div class="sv py">\n{hero()}\n{services(C)}\n{coming(C)}\n{apart(C)}\n{ask(C)}\n</div>'


def close(C):
    return f"""<div class="sv py"><section class="dq-join"><h2>There is room beside us</h2><div><p>Come to pray, or come on Sunday and stay to say hello.</p><p class="sv-act"><a class="btn btn-clay" href="visit.html">Plan your visit</a><a class="sv-go" href="#services">See the prayer services {GO}</a></p></div></section></div>"""


# ---- detail pages --------------------------------------------------------
def join(h, p):
    return f"""<section class="dq-join"><h2>{h}</h2><div><p>{p}</p><p class="sv-act"><a class="btn btn-clay" href="{MAP}" rel="noopener" target="_blank">Get directions</a><a class="sv-go" href="testimonies.html#prayer">Ask us to pray {GO}</a></p></div></section>"""


def rail(C, here):
    a = "".join(f'<a href="{p["link"]}"{" aria-current=page" if p["id"] == here else ""}>{e(p["name"])}</a>' for p in progs(C) if p["link"].startswith("prayer-"))
    return f'<nav class="dq-rail" aria-label="Prayer services"><a class="dq-all" href="testimonies.html"><span aria-hidden="true">←</span> Prayers &amp; Testimonies</a><div>{a}</div></nav>'


def fallow(C):
    n = 13
    rows = "".join(f'<path d="M720 0L{round(720 + (i - n / 2 + .5) * 330)} 420"/>' for i in range(n))
    steps = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in (("Worship", "The morning starts with song and thanksgiving."), ("A short word", "Five to seven minutes of teaching, so that you “pray from a place of understanding”."),
                                                                     ("Prayer", "Most of the hour. Someone leads, and the whole room prays aloud together."), ("Blessing", "You are sent into the week with a blessing.")))
    return f"""<div class="sv fg"><section class="fg-hero" aria-labelledby="h"><div class="fg-t"><p class="dq-k">Every {e(prog(C, "fallow-ground")["day"])}, {e(when(C, "fallow-ground"))}</p><h1 id="h">Breaking the Fallow Ground</h1></div>
 <div class="fg-field" data-in><svg viewBox="0 0 1440 420" preserveAspectRatio="none" aria-hidden="true">{rows}</svg><figure>{img("monday", "Worship leaders stand together on the LCC stage at a Monday morning prayer service", "(max-width:760px) 90vw, 58vw", True)}<figcaption>A Monday morning at LCC, 11 August 2025</figcaption></figure></div></section>
<section class="fg-why" aria-labelledby="w"><div><h2 id="w">Ground nobody has worked</h2><p class="dq-lead">Fallow ground is land left unploughed. Nothing you sow there will grow until someone breaks it open.</p>
 <p>The church has explained the name this way: the ground is our own hearts, and also the fields we work in. Until it is broken, there is no fruit. So the week begins with prayer, before anything else is planted.</p></div>
 <blockquote><p>Break up your fallow ground: for it is time to seek the Lord.</p><cite>Hosea 10:12, KJV. See also Jeremiah 4:3.</cite></blockquote></section>
<section class="fg-hour" aria-labelledby="o" data-in><h2 id="o">One hour, before work</h2><ol>{steps}</ol></section>
<section class="py-films" aria-labelledby="f"><h2 id="f">Sit in on a Monday</h2><div>{film("pXF2362inF8", "Why it has this name", "21 October 2024")}{film("gEuqgG3-ru4", "Praying for the works of our hands", "13 October 2025")}</div></section>
{join("Start the week in prayer", "Everyone is welcome. Come as you are dressed for work.")}{rail(C, "fallow-ground")}</div>"""


def axis(rows, a=17.5, b=20.5):
    x = lambda t: (int(t[:2]) + int(t[3:]) / 60 - a) / (b - a)
    bars = "".join(f'<li class="{c}" style="--a:{x(s):.4f};--w:{x(z) - x(s):.4f}"><b>{e(n)}</b><span>{span((s, z))}</span></li>' for n, s, z, c in rows)
    return f'<ol class="re-axis">{bars}</ol>'


def ruach(C):
    p = prog(C, "ruach-elohim")
    big = "".join(f'<li><small>{n}</small><b>{clock(s[0])[0]}</b><span>to {" ".join(clock(s[1]))}</span></li>' for n, s in zip(("First session", "Second session", "Third session"), p["sessions"]))
    return f"""<div class="sv re"><section class="re-hero" aria-labelledby="h"><div class="re-t"><p class="dq-k">Every {e(p["day"])} evening</p><h1 id="h">Ruach <br>Elohim</h1><p class="dq-lead">The church calls it “our corporate prayer meeting”. It brings the working week to a close.</p></div>
 <figure>{img("cry", "A woman prays aloud with her eyes closed, others praying around her", "(max-width:760px) 100vw, 56vw", True, "50% 30%")}</figure>
 <ol class="re-ses" aria-label="Session times">{big}</ol></section>
<section class="re-name" aria-labelledby="n" data-in><h2 id="n">What the words mean</h2><dl><div><dt lang="he-Latn">Ruach</dt><dd>Hebrew for spirit, and also for breath and wind.</dd></div><div><dt lang="he-Latn">Elohim</dt><dd>Hebrew for God.</dd></div></dl>
 <p>The two words stand together in the second verse of the Bible: “And the Spirit of God moved upon the face of the waters.” <cite>Genesis 1:2, KJV</cite></p></section>
<section class="re-com" aria-labelledby="c"><div><h2 id="c">Some Fridays, communion too</h2><p>On these evenings Holy Communion is shared between the two sessions, and the evening runs longer. In 2026 it happened on 24 July, 28 August and 25 September, with Rev. Elijah Mwangi.</p><p>The church announces the next one on Sundays and on <a href="{e(C["social"]["facebook"])}" rel="noopener" target="_blank">Facebook</a>.</p></div>
 <figure>{img("poster-ruach-august-2026", "Church poster for the Ruach Elohim prayer service on Friday 28 August 2026, with Rev. Elijah Mwangi in prayer", "(max-width:760px) 80vw, 32vw")}</figure>
 {axis((("Prayer", "17:30", "18:30", ""), ("Holy Communion", "18:30", "19:00", "is-c"), ("Prayer", "19:00", "20:30", "")))}</section>
{join("Bring the week with you", "Whatever Friday has left you carrying, you can put it down here.")}{rail(C, "ruach-elohim")}</div>"""


def kesha(C):
    p = prog(C, "kesha")
    A = [x for x in json.loads((ROOT / "data/event_archive.json").read_text(encoding="utf-8")) if x["public"]]
    today = datetime.date.today().isoformat()
    past = [x for x in A if x["end"] < today and re.search(r"kesha|vigil|crossover", x["title"], re.I)]
    y = lambda x: f'https://www.youtube.com/watch?v={x["video"]}'
    def row(x):
        go = f'<a href="{y(x)}" data-film="{e(x["video"])}" data-title="{e(x["title"])}" rel="noopener" target="_blank">Watch<span class="sr-only"> {e(x["title"])}</span></a>' if x["video"] else ""
        return f'<li><time datetime="{x["start"]}">{e(x["when"])}</time><b>{e(x["title"])}</b>{go}</li>'
    cross = sorted((x for x in past if x["title"].startswith("Crossover")), key=lambda x: x["start"], reverse=True)
    rest = sorted((x for x in past if x not in cross and x["start"][:4] != "2026"), key=lambda x: x["start"], reverse=True)
    done = "".join(f'<li data-id="{e(x["id"])}"><time datetime="{x["date"]}">{e(long_date(x["date"]).split(" ", 1)[1])}</time><b>{e(x["title"])}</b></li>' for x in sorted(finished(C), key=lambda x: x["date"], reverse=True) if x["programme"] == "kesha")
    later = "".join(f'<li hidden data-id="{e(x["id"])}" data-after="{ends(x).isoformat()}"><time datetime="{x["date"]}">{e(long_date(x["date"]).split(" ", 1)[1])}</time><b>{e(x["title"])}</b></li>' for x in upcoming(C) if x["date"] and x["programme"] == "kesha")
    hrs = "".join(f"<li>{t}</li>" for t in ("9:30", "10", "11", "12", "1", "2", "3", "4", "5:00"))
    nights = (("poster-kesha-august-2026", "7 August 2026", "With the One Accord Gospel Ministers", "Church poster for the all night prayer Kesha on Friday 7 August 2026"),
              ("poster-kesha-october-2026", "2 October 2026", "Prayer Night Kesha", "Church poster for the prayer night Kesha on Friday 2 October 2026"),
              ("poster-kesha-november-2026", "6 November 2026", "“Contending for Spiritual Consciousness”", "Church poster for the all night prayer Kesha on Friday 6 November 2026"))
    po = "".join(f'<li>{img(s, a, "(max-width:760px) 62vw, 28vw")}<p><b>{d}</b>{e(t)}</p></li>' for s, d, t, a in nights)
    return f"""<div class="sv kn py"><section class="kn-hero" aria-labelledby="h">{NIGHT("100vw", True)}<div><h1 id="h">Kesha</h1><p class="dq-lead">In Swahili, to stay awake through the night. Once a month, LCC stays awake to pray.</p></div></section>
<section class="kn-hours" aria-labelledby="hr" data-in><h2 id="hr">Until morning</h2><p class="dq-lead">In October and November 2026 the night ran from 9:30 pm to 5:00 am. That is seven and a half hours of prayer and worship.</p><ol aria-hidden="true">{hrs}</ol></section>
{coming(C)}
<section class="kn-2026" aria-labelledby="k6"><h2 id="k6">Three Fridays in 2026</h2><ul tabindex="0" aria-labelledby="k6">{po}</ul></section>
<section class="kn-cross" id="crossover" aria-labelledby="cr"><figure>{img("cross-choir", "A choir in red and black sings at the Crossover Kesha on 31 December 2024", "(max-width:760px) 100vw, 58vw")}<figcaption>Crossover Kesha, 31 December 2024</figcaption></figure>
 <div><h2 id="cr">The night the year turns</h2><p class="dq-lead">On 31 December the church crosses into the new year together.</p><ul class="kn-list" data-pray-done="kesha">{later}{done}{"".join(row(x) for x in cross)}</ul></div></section>
<section class="kn-past" id="past" aria-labelledby="ps"><h2 id="ps">Earlier nights</h2><ul class="kn-list">{"".join(row(x) for x in rest)}</ul></section>
{join("Will you watch with us?", "There is a Kesha every month. The date is announced on Sundays and on the church’s Facebook page.")}{rail(C, "kesha")}</div>"""


def pages(C):
    """file: (title, description, body)"""
    out = {}
    if prog(C, "fallow-ground"): out["prayer-fallow-ground.html"] = ("Breaking the Fallow Ground", f"Monday morning prayer at LCC Nakuru, {when(C, 'fallow-ground')}. What the name means and how the hour runs. Everyone is welcome.", fallow(C))
    if prog(C, "ruach-elohim"): out["prayer-ruach-elohim.html"] = ("Ruach Elohim", f"Friday evening prayer at LCC Nakuru, {when(C, 'ruach-elohim')}.", ruach(C))
    if prog(C, "kesha"): out["prayer-kesha.html"] = ("Kesha: nights of prayer", "Kesha at LCC Nakuru: a whole night of prayer and worship every month, the Crossover on 31 December, and nights already held.", kesha(C))
    return out
