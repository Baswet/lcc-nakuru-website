"""Events page (events.html): seven sections, each following its own blueprint.
See research/events/section-blueprint-register.md. Facts come from data/event_archive.json and data/content.json only."""
import upgrade_pages
import datetime, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = "assets/img/events/"
e = lambda s: html.escape(str(s or ""), quote=True)
D = datetime.date.fromisoformat

ARROW = '<svg class="ex-arr" viewBox="0 0 60 24" aria-hidden="true"><path d="M0 12h57M45 1l12 11-12 11" fill="none" stroke="currentColor" stroke-width="3"/></svg>'
DOWN = '<svg class="ex-dn" viewBox="0 0 34 34" aria-hidden="true"><path d="M2 2l28 28M30 6v24H6" fill="none" stroke="currentColor" stroke-width="6"/></svg>'
TALL = '<svg class="ex-tall" viewBox="0 0 30 30" aria-hidden="true"><path d="M15 1v27M2 15l13 13 13-13" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'

# The word EVENTS drawn from bars, a triangle and half discs, touching edge to edge.
WORD = ("M0 0H205V108H120V165H205V273H120V330H205V438H0Z"
        "M215 0H322L347 96 372 0H479L403 438H291Z"
        "M489 0H694V108H609V165H694V273H609V330H694V438H489Z"
        "M704 0H804L854 190V0H944V438H844L794 248V438H704Z"
        "M954 0H1179V120H1127V438H1006V120H954Z"
        "M1425 0H1325.500A136.500 136.500 0 0 0 1325.500 273H1288.500A28.500 28.500 0 0 1 1288.500 330H1189V438H1288.500A136.500 136.500 0 0 0 1288.500 165H1325.500A28.500 28.500 0 0 1 1325.500 108H1425Z")
# EDGE, tall and narrow, with a gap in the first letter for the small word.
EDGE = ("M0 0H316V84H84V140H0ZM0 268H84V372H280V456H84V622H316V706H0Z"
        "M350 0H516A150 150 0 0 1 666 150V556A150 150 0 0 1 516 706H350ZM434 84V622H512A70 70 0 0 0 582 552V154A70 70 0 0 0 512 84Z"
        "M1016 240H932V154A70 70 0 0 0 862 84H854A70 70 0 0 0 784 154V552A70 70 0 0 0 854 622H862A70 70 0 0 0 932 552V440H870V356H1016V556A150 150 0 0 1 866 706H850A150 150 0 0 1 700 556V150A150 150 0 0 1 850 0H866A150 150 0 0 1 1016 150Z"
        "M1050 0H1366V84H1134V311H1330V395H1134V622H1366V706H1050Z")
CAT = {"Conference": "var(--red-ui)", "Worship": "var(--brand)", "Prayer": "var(--ink)", "Leadership": "#7C86A8", "Youth": "var(--tint)",
       "Celebration": "#F08A96", "Outreach": "#4E7BB5", "Church life": "var(--mist)"}
# Event photographs used in place of a generic film still.
STILLS = {"Thanksgiving Sunday 2026": "thanksgiving-worship", "Praise Express Service, October 2026": "praise-express-b"}
# Photographs whose event is confirmed by the original post or gallery.
CAPS = {"2026-12": [("thanksgiving-singers", "Singers on stage at Thanksgiving Sunday, 6 December 2026"), ("thanksgiving-worship", "Worship at Thanksgiving Sunday, 6 December 2026")],
        "2026-10": [("praise-express-b", "The choir on stage at Praise Express, October 2026"), ("praise-express-a", "Singers at Praise Express, October 2026"), ("praise-express-c", "Worship at Praise Express, October 2026")],
        "2027-03": [("conference-standing", "Delegates standing at the Cutting Edge Conference, 2018"), ("conference-prayer", "Prayer at the Cutting Edge Conference, 2018")]}


PLAY = '<svg class="st-tri" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.500-7.500z"/></svg>'
# The event that opens each year: number in the archive -> main picture (or the still from its own film), further photographs from the same event.
LEADS = {80: (IMG + "thanksgiving-worship-900.webp", (("thanksgiving-singers-900", "Singers on stage at Thanksgiving Sunday 2026"), ("thanksgiving-arrival-800", "Members welcome guests at Thanksgiving Sunday 2026"))),
         55: (2, ()), 43: (2, ()), 36: (2, ()), 20: (2, ()), 12: (2, ()),
         6: (2, ()), 1: (IMG + "conference-hall-1536.webp", (("conference-prayer-900", "Prayer at the Cutting Edge Conference, 2018"), ("conference-standing-900", "Delegates standing at the Cutting Edge Conference, 2018")))}


def short(a, b, year=False):
    a, b = D(a), D(b)
    y = f" {b.year}" if year else ""
    if a == b: return f"{a.day} {a:%b}{y}"
    if a.month == b.month: return f"{a.day}–{b.day} {b:%b}{y}"
    return f"{a.day} {a:%b} – {b.day} {b:%b}{y}"


def arch(C):
    """Public archive records, plus anything the church office has added to past_events since."""
    A = [x for x in json.loads((ROOT / "data/event_archive.json").read_text(encoding="utf-8")) if x["public"]]
    seen = {x["title"].lower() for x in A} | {x["page"] for x in A if x["page"]}
    return A, seen


def src_of(x):
    return next((s for s in x["sources"] if "facebook.com" in s or "youtube.com" in s), "") or (x["sources"] or [""])[0]


def render(C, UPCOMING, CONF, ev_slug):
    A, seen = arch(C)
    extra = [p for p in C["past_events"] if ev_slug(p) not in seen and p["title"].lower() not in seen]
    today = datetime.date.today()
    past = [x for x in A if D(x["end"]) < today]
    cf, S = C["conference"], C["services"]["items"]
    days = (D(CONF["end"]) - D(CONF["start"])).days + 1
    conf_on = D(CONF["end"]) >= today
    when = f'{D(CONF["start"]).day} {D(CONF["start"]):%B} – {D(CONF["end"]).day} {D(CONF["end"]):%B %Y}'
    reg = e(CONF["external"])
    out = lambda s: f' rel="noopener" target="_blank"' if s.startswith("http") else ""

    # A. hero -------------------------------------------------------------
    hero = f"""<section class="ex-hero" aria-labelledby="ex-h1">
 <nav class="ex-index" aria-label="On this page"><a href="#upcoming" style="--c:var(--brand);--t:#fff">Coming up</a><a href="#conference" style="--c:var(--brand-deep);--t:#fff">Cutting Edge 2027</a><a href="#calendar" style="--c:var(--tint)">The year 2027</a><a href="#archive" style="--c:var(--mist)">Past events</a><a href="#weekly" style="--c:var(--tint)">Every week</a><a href="#join" style="--c:var(--mist)">Join us</a></nav>
 <div class="ex-pic"><div class="ex-word"><h1 id="ex-h1" class="sr-only">Events at Life Celebration Centre</h1></div></div>
 {f'<a class="ex-reg" href="{reg}" rel="noopener" target="_blank">Register<span class="sr-only"> for Cutting Edge Conference 2027 (opens the official conference site)</span>{DOWN}</a>' if conf_on else ''}
 <p class="ex-place">Life Celebration Centre, Nakuru<br>{f'Next: {short(CONF["start"], CONF["end"], True)}' if conf_on else 'Dates announced on Facebook'}</p>
</section>"""

    # B. upcoming ---------------------------------------------------------
    rows = ""
    for ev in UPCOMING:
        th = f'<img src="{IMG}conference-hall-900.webp" alt="" width="110" height="70" loading="lazy" decoding="async">' if ev is CONF else ""
        rows += f'<li{f""" data-until="{ev["hide"]}" """ if ev.get("hide") else ""}><a href="{e(ev["url"])}"><b>{e(ev["title"])}</b>{th}{ARROW}<small>{e(short(ev["start"], ev["end"]))}<span class="ex-yr">, {ev["end"][:4]}</span></small></a></li>'
    if conf_on:
        rows += f'<li><a href="{reg}" rel="noopener" target="_blank"><b>Day or boarding delegate</b>{ARROW}<small>Register online<span class="sr-only"> (opens the official conference site)</span></small></a></li>'
        rows += f'<li><a href="{e(cf["volunteer"])}" rel="noopener" target="_blank"><b>Volunteer at the conference</b>{ARROW}<small>Online form<span class="sr-only"> (opens the official conference site)</span></small></a></li>'
    def last(k):
        return max((x for x in past if k in x["title"] and x["role"] == "host"), key=lambda x: x["start"], default=None)
    tba = ""
    for k, name in (("Crossover", "Crossover Kesha"), ("Praise Express", "Praise Express Service"), ("All Night Prayer Kesha", "All Night Prayer Kesha"), ("Leaders", "Leaders’ Summit"), ("Thanksgiving Sunday", "Thanksgiving Sunday")):
        x = last(k)
        if x and not any(k in u["title"] for u in UPCOMING): tba += f'<li><a href="#archive" data-ex-find="{x["start"][:4]}|{e(x["no"])}"><small>Last held<br>{e(x["when"])}</small><b>{e(name)}</b>{"<i>Every month</i>" if name == "All Night Prayer Kesha" else ""}</a></li>'
    upcoming = f"""<section class="ex-up" id="upcoming" aria-labelledby="up-h">
 <h2 id="up-h">Coming up at LCC</h2>
 <p class="ex-sub"><a href="#calendar">Calendar</a><a href="#archive">Archive</a><a href="{e(C["social"]["facebook"])}" rel="noopener" target="_blank">Announcements on Facebook</a></p>
 <h3>Confirmed</h3><ul class="ex-rows">{rows or '<li><p>No confirmed dates at the moment.</p></li>'}</ul>
 <h3>From past years</h3><ul class="ex-rows ex-tba">{tba}</ul>
</section>"""

    # C. calendar ---------------------------------------------------------
    first = f"{today.year}-01"
    months = {}
    for x in A:
        if x["precision"] != "year" and x["start"][:7] >= min(first, "2026-01") : months.setdefault(x["start"][:7], []).append(dict(t=x["title"], s=x["start"], e=x["end"], c=x["cat"], w="" if x["precision"] == "day" else f"{D(x['start']):%B}", n=x["theme"] if len(x["theme"]) < 60 else "", v=x["video"], role=x["role"], time=x["time"], h=x["page"]))
    for ev in UPCOMING:
        m = months.setdefault(ev["start"][:7], [])
        if not any(i["t"] == ev["title"] for i in m): m.append(dict(t=ev["title"], s=ev["start"], e=ev["end"], c=ev["category"], n="Commissioning for the Global Mission" if ev is CONF else "", v="", role="host", time="", h=ev["url"], up=1))
    cols = ""
    for m in sorted(months):
        its = sorted(months[m], key=lambda i: i["s"]); d = D(m + "-01"); caps = list(CAPS.get(m, []))
        blocks = [f'<div class="ex-e"><h4>{f"""<a href="{e(i["h"])}">{e(i["t"])}</a>""" if i["h"] else e(i["t"])}</h4><p>{e(i["n"])}{"<br>" if i["n"] and i["role"] != "host" else ""}{"National church event" if i["role"].startswith("national") else ""}</p><p class="ex-t"><time datetime="{i["s"]}">{e(i.get("w") or short(i["s"], i["e"]))}</time><i style="background:{CAT.get(i["c"], "var(--brand)")}"></i><span class="sr-only">{e(i["c"])}</span></p></div>' for i in its]
        pics = [f'<img class="ex-cap{" ex-o" if k else ""}" src="{IMG}{s}-{480 if k else 900}.webp" alt="{e(a)}" loading="lazy" decoding="async">' for k, (s, a) in enumerate(caps)]
        if not pics: pics = [f'<span class="ex-cap ex-blank" style="--c:{CAT.get(its[0]["c"], "var(--brand)")}" aria-hidden="true"></span>']
        # photographs sit directly under the event they show
        at = next((k for k, i in enumerate(its) if i["t"].split(" Service")[0].split(" 20")[0] in {"2026-12": "Thanksgiving Sunday", "2026-10": "Praise Express"}.get(m, "")), len(its) - 1) if caps else len(its) - 1
        seq = blocks[:at + 1] + pics + blocks[at + 1:]
        if m == CONF["start"][:7] and caps: seq.append('<p class="ex-cr">Photographs: 2018 conference</p>')
        cols += f'<li class="{"is-up" if m + "-31" >= today.isoformat() and any(i.get("up") for i in its) else ""}" id="m{m}"><h3><b aria-hidden="true">{d:%m}</b><small>{d:%b} <span>{d.year}</span></small></h3>{"".join(seq)}</li>'
    used = [c for c in CAT if any(i["c"] == c for v in months.values() for i in v)]
    calendar = f"""<section class="ex-cal" id="calendar" aria-labelledby="cal-h"><div class="wrap">
 <h2 id="cal-h">Event <br>calendar</h2>
 <div class="ex-calbar"><span>Months with a dated event</span><span class="ex-ctl"><button type="button" data-ex-cal="-1" aria-controls="ex-cols" aria-label="Earlier months">{ARROW}</button><button type="button" data-ex-cal="1" aria-controls="ex-cols" aria-label="Later months">{ARROW}</button></span></div>
 <ol class="ex-cols" id="ex-cols" tabindex="0" aria-label="Events by month">{cols}</ol>
 <ul class="ex-key" aria-label="Colour key">{"".join(f'<li><i style="background:{CAT[c]}"></i>{c}</li>' for c in used)}</ul>
</div></section>"""

    # D. featured conference ----------------------------------------------
    film = "65xaXc3ghw8"
    prog = "".join(f'<li><b>{e(p["day"])}</b><span>{e(p["what"])}</span><small>{e(p["time"])}</small></li>' for p in cf["programme"])
    feature = f"""<section class="ex-feat" id="conference" aria-labelledby="cf-h">
 <h2 class="sr-only" id="cf-h">Cutting Edge Conference 2027</h2>
 <div class="ex-fw"><svg viewBox="0 0 1366 706" aria-hidden="true"><defs><clipPath id="edge" clip-rule="evenodd"><path clip-rule="evenodd" d="{EDGE}"/></clipPath></defs>
  <g clip-path="url(#edge)"><rect width="1366" height="706" fill="var(--brand)"/><image href="{IMG}conference-hall-1536.webp" x="0" y="-100" width="1366" height="911" preserveAspectRatio="xMidYMid slice"/>
   <circle cx="42" cy="30" r="150" fill="var(--tint)"/><path d="M0 706V470L150 620 330 520V706Z" fill="var(--brand)"/><path d="M350 0H560L350 250Z" fill="var(--tint)"/><path d="M560 706A150 150 0 0 0 690 540V706Z" fill="var(--tint)"/><circle cx="700" cy="60" r="120" fill="var(--brand)"/><path d="M690 560L870 706H690Z" fill="var(--snow)"/><path d="M1366 0V300A300 300 0 0 1 1066 0Z" fill="var(--mist)"/><path d="M1050 706L1366 560V706Z" fill="var(--brand)"/><circle cx="1070" cy="560" r="70" fill="var(--tint)"/></g></svg>
  <span class="ex-small" aria-hidden="true">Cutting</span>
  <div class="ex-ticket"><p>Cutting Edge Conference</p><p class="ex-tk-d">{D(CONF["start"]).day} {D(CONF["start"]):%b} – {D(CONF["end"]).day} {D(CONF["end"]):%b}</p><p class="ex-tk-y"><span>{CONF["end"][:4]}</span></p><p class="ex-tk-p">Freehold · Nakuru</p><a href="{reg}" rel="noopener" target="_blank">Register{ARROW}<span class="sr-only"> (opens the official conference site)</span></a></div>
 </div>
 <div class="ex-frow"><h3>{e(cf["theme"])}</h3><div><div class="frame ex-film"><img src="https://i.ytimg.com/vi/{film}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><button class="play" type="button" data-yt="{film}" aria-label="Play video: {e(next((v["title"] for v in C["videos"] if v["id"] == film), "Cutting Edge Conference"))}"></button></div>
  <p>Hosted by LCC on General Kariba Street, Freehold. {e(cf["anchor"])}. With {e(", ".join(f"{s['name']} ({s['from'].replace('Convener – ', 'convener, ')})" for s in cf["speakers"]))}.</p>
  <ul class="ex-prog">{prog}</ul>
  <p class="ex-flinks"><a href="conference.html">Conference page</a><a href="{e(cf["volunteer"])}" rel="noopener" target="_blank">Volunteer<span class="sr-only"> (opens the official conference site)</span></a><a href="mailto:{e(cf["email"])}">Ask a question</a></p></div></div>
</section>"""

    # E. archive, F. programme, G. invitation: one design. Record: design-research/ ------------------
    lab = {"host": "", "national-at-lcc": "National event held at LCC", "national-streamed": "National church event, shown on LCC’s channel", "visiting": "LCC as guest"}

    def entry(x, lead=False):
        t, vid, link = e(x["title"]), x["video"], x["page"] or (("https://www.youtube.com/watch?v=" + x["video"]) if x["video"] else src_of(x))
        po = IMG + "poster-" + x["poster"] + "-640.webp"
        shot, more = LEADS.get(x["no"], ("", ())) if lead else (IMG + STILLS[x["title"]] + "-480.webp" if x["title"] in STILLS else "", ())
        if isinstance(shot, int): shot = f"https://i.ytimg.com/vi/{e(vid)}/maxres{shot}.jpg"
        src = shot or (f"https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg" if vid else po if x["poster"] and (ROOT / po).exists() else IMG + "conference-notes-480.webp" if x["poster"] == "gallery-2018" else "")
        alt = "" if vid else f"Official poster for {t}" if src.startswith(IMG + "poster") else ""
        size = 'width="1280" height="720"' if lead else 'width="480" height="360"'
        pic = f'<img src="{src}" alt="{alt}" {size} loading="lazy" decoding="async">' if src else ""
        if vid: pic = f'<a class="pe-pic" href="https://www.youtube.com/watch?v={e(vid)}" data-film="{e(vid)}" data-title="{t}" rel="noopener" target="_blank">{pic}<i>{PLAY}</i><span class="sr-only">Play video: {t}</span></a>'
        elif pic: pic = f'<div class="pe-pic">{pic}</div>'
        else: pic = '<div class="pe-pic is-none" aria-hidden="true"></div>'
        if more: pic = f'<div class="pe-set">{pic}{"".join(f"""<img src="{IMG}{s}.webp" alt="{e(a)}" width="900" height="600" loading="lazy" decoding="async">""" for s, a in more)}</div>'
        go = "Event page" if x["page"] else "Watch on YouTube" if vid else "See it on Facebook" if "facebook.com" in link else "More about this event"
        ve = "LCC, Nakuru" if x["venue"].startswith("LCC, Kariba") else x["venue"]
        a, b = D(x["start"]), D(x["end"])
        day = "" if x["precision"] != "day" else f"{a.day}" if a == b else f"{a.day}–{b.day}" if a.month == b.month else f"{a.day} {a:%b} – {b.day} {b:%b}"
        return (f'<li class="pe-e{" is-lead" if lead else ""}{" is-long" if len(day) > 5 else ""}" data-cat="{e(x["cat"])}" id="ev{x["no"]}"><p class="pe-d"><time datetime="{x["start"]}">{day}<span class="{"" if lead else "sr-only"}"> {e(x["when"]) if not day else f"{a:%B} {a.year}" if lead or a.month == b.month else a.year}</span></time></p>{pic}'
                f'<div class="pe-t"><p class="pe-k">{e(x["cat"])}{f", {e(ve)}" if ve else ""}</p><h4><a href="{e(link)}"{out(link)}>{t}</a></h4><p>{e(x["summary"])}{f" <em>{lab[x['role']]}.</em>" if lab[x["role"]] else ""}</p><p class="pe-go" aria-hidden="true">{go}</p></div></li>')

    years = sorted({x["start"][:4] for x in past}, reverse=True)
    ys = ""
    for y in years:
        g, cover = {}, next((x for x in past if x["no"] in LEADS and x["start"][:4] == y), None)
        for x in sorted((x for x in past if x["start"][:4] == y and x is not cover), key=lambda x: (x["precision"] != "year", x["start"]), reverse=True):
            g.setdefault(f'{D(x["start"]):%B}' if x["precision"] != "year" else "Date not recorded", []).append(x)
        ms = (f'<ol class="pe-cover">{entry(cover, True)}</ol>' if cover else "")
        if y == years[0] and extra:
            ms += '<div class="pe-m"><h4 class="pe-mh">Added by the office</h4><ol>' + "".join(f'<li class="pe-e" data-cat="{e(p["category"])}"><p class="pe-d"></p><div class="pe-pic is-none" aria-hidden="true"></div><div class="pe-t"><p class="pe-k">{e(p["category"])}</p><h4><a href="{ev_slug(p)}">{e(p["title"])}</a></h4><p>{e(p["when"])}. {e(p["summary"])}</p><p class="pe-go" aria-hidden="true">Event page</p></div></li>' for p in extra) + "</ol></div>"
        ms += "".join(f'<div class="pe-m"><h4 class="pe-mh">{m}</h4><ol>{"".join(entry(x) for x in v)}</ol></div>' for m, v in g.items())
        ys += f'<div class="pe-y" data-year="{y}"><h3>{y}</h3>{ms}</div>'
    cats = [c for c in CAT if any(x["cat"] == c for x in past)]
    archive = f"""<section class="st pe" id="archive" aria-labelledby="arc-h" data-pe><div class="pe-head"><h2 id="arc-h">Past events</h2><p>{len(past) + len(extra)} records, {years[-1]} to {years[0]}</p></div>
 <div class="pe-years" role="group" aria-label="Year" hidden>{"".join(f'<button type="button" data-y="{y}" aria-pressed="{"true" if y == years[0] else "false"}">{y}</button>' for y in years)}<button type="button" data-y="" aria-pressed="false">All years</button></div>
 <div class="pe-cats" role="group" aria-label="Category" hidden><button type="button" data-c="" aria-pressed="true">All<sup></sup></button>{"".join(f'<button type="button" data-c="{c}" aria-pressed="false">{c}<sup></sup></button>' for c in cats)}</div>
 <p class="pe-n" role="status" hidden></p>
 <div class="pe-list">{ys}</div>
 <p class="pe-more" hidden><button type="button" class="btn"></button></p>
 <p class="pe-links">Look further: <a href="sermons.html">film library</a>, <a href="news.html#gallery">photographs</a> and <a href="conference.html">every conference since 2018</a>.</p>
</section>"""

    # F. regular programme ------------------------------------------------
    sun = [s for s in S if s["day"] == "Sunday"]
    def clock(s):
        a, b = s["time"].split(" – ")
        h = lambda v: int(v.split(":")[0]) % 12 + 12 * (v.endswith(("pm", "noon"))) + int(v.split(":")[1][:2]) / 60
        return a, b, h(a), h(b)
    big, bar = "", ""
    for n, s in enumerate(sun):
        a, b, x0, x1 = clock(s)
        big += (f'<li><p class="rp-time"><b>{e(a.split(" ")[0])}</b><span>{e(a.split(" ")[1])}<br>to {e(b)}</span></p><h3>{e(s["name"])}</h3><p>{e(s["detail"])}</p>'
                + (f'<p><a class="rp-w" href="{e(s["watch"])}" data-film="{e(s["watch"].split("v=")[-1])}" data-title="Sunday {e(s["name"])}" rel="noopener" target="_blank">Watch the {e(s["name"])}</a></p>' if s.get("watch") else f'<p><a class="rp-w rp-ya" href="{e(s["link"])}">Meet Youth Ablaze</a></p>' if s.get("link") else "") + "</li>")
        bar += f'<i style="--a:{(x0 - 7) / 8:.4f};--b:{(x1 - x0) / 8:.4f}"></i>'
    hrs = "".join(f'<span style="--a:{(h - 7) / 8:.4f}">{"noon" if h == 12 else h if h < 12 else h - 12}</span>' for h in range(7, 16))
    rest = ""
    for s in S:
        if s["day"] == "Sunday": continue
        w = s.get("watch")
        rest += (f'<li><h3>{e({"Kesha (night of prayer)": "Kesha, night of prayer"}.get(s["name"], s["name"]))}</h3><p>{e(s["detail"])}</p><p class="rp-when">{e({"After service": "After each service. Times vary."}.get(s["day"]) or "Dates announced on Facebook")}</p>'
                 + (f'<p><a class="rp-w" href="{e(w)}" data-film="{e(w.split("v=")[-1])}" data-title="{e(s["name"])}" rel="noopener" target="_blank">Watch the last one</a></p>' if w else "") + "</li>")
    ph = C["contact"]
    weekly = f"""<section class="st rp" id="weekly" aria-labelledby="wk-h"><div class="rp-top"><h2 id="wk-h">Regular church programme</h2><p class="rp-sun">Every <em>Sunday</em></p></div>
 <img class="rp-pic" src="{IMG}sanctuary-service-1400.webp" srcset="{IMG}sanctuary-service-800.webp 800w, {IMG}sanctuary-service-1400.webp 1400w" sizes="(max-width:760px) 100vw, 40vw" alt="The congregation standing in the sanctuary during a service" width="1400" height="933" loading="lazy" decoding="async" data-in="clip">
 <ol class="rp-big">{big}</ol>
 <div class="rp-bar" aria-hidden="true">{bar}{hrs}</div>
 <ul class="rp-rest">{rest}</ul>
 <p class="rp-foot">These gatherings are separate from the special events above. General Kariba Street, Freehold, Nakuru. <a href="tel:{e(ph["phone_intl"])}">{e(ph["phone"])}</a>, <a href="services.html#week">the midweek meetings</a>.</p>
</section>"""

    # G. final invitation -------------------------------------------------
    join = f"""<section class="st ji" id="join" aria-labelledby="jn-h"><h2 id="jn-h">Join us</h2>
 <a class="ji-a" href="visit.html"><span class="ji-p" data-in="clip"><img src="{IMG}thanksgiving-arrival-1400.webp" srcset="{IMG}thanksgiving-arrival-800.webp 800w, {IMG}thanksgiving-arrival-1400.webp 1400w" sizes="(max-width:760px) 100vw, 60vw" alt="Church members welcoming guests at Thanksgiving Sunday 2026" width="1400" height="933" loading="lazy" decoding="async"></span><b>Come in person</b><span class="ji-s">Plan your visit. Freehold, Nakuru.<br>Sunday, {", ".join(e(s["time"].split(" – ")[0]) for s in sun[:-1])} and {e(sun[-1]["time"].split(" – ")[0])}.</span></a>
 <a class="ji-b" href="https://live.lcc.germaineinstitute.ac.ke/"><span class="ji-p" data-in="clip"><img src="{IMG}sanctuary-stage-1400.webp" srcset="{IMG}sanctuary-stage-800.webp 800w, {IMG}sanctuary-stage-1400.webp 1400w" sizes="(max-width:760px) 100vw, 40vw" alt="The LCC sanctuary stage with its red steps and screens" width="1400" height="933" loading="lazy" decoding="async"></span><b>Watch live</b><span class="ji-s">Live on YouTube.<br>Every Sunday.</span></a>
 <p class="ji-end">Come as you are.</p>
</section>"""
    return hero + upcoming + feature + upgrade_pages.year() + upgrade_pages.men() + archive + weekly + join, WORD
