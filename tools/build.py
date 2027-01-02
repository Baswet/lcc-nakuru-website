#!/usr/bin/env python3
"""Build the LCC static site from data/content.json.

Usage:  python3 tools/build.py            (writes *.html, sitemap.xml, robots.txt in the site root)
Only facts in content.json are published. Unverified items carry "verified": false and render as "to be confirmed".
"""
import hashlib, itertools, json, html, datetime, pathlib, re, shutil, subprocess, sys, urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import contact_page  # contact.html
import ministries_page  # ministries.html
import loop_page  # loop.html
import event_stage
import fellowship_page  # homepage: Faith grows together, the moving strip
import mission_page  # homepage: our mission, partner with us
import sermon_page
import story_pages  # church family, news, sermons
import give_page
import about_page  # About: hero, identity, leaders in brief, the family ribbon, the invitation
import watch_live  # the WATCH LIVE invitation to the online church
import found_pages  # values, history, four components, milestones, emblem verse, leadership
import studio_pages  # emblem-led sections: home, about, ministries, visit
import departments_page  # departments.html and the nine department pages
import homes_page
import outreach_pages  # community outreach, care, store, child of destiny, thursday class, home churches
import momentum_page, youth_film
import conference_page, destiny_page, truth_page, support, wecare_page  # we-care.html
import church_parts  # history, leadership structure, the week, numbers
import events_page  # the seven sections of events.html

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data/content.json").read_text(encoding="utf-8"))
S, CT, SO = C["site"], C["contact"], C["social"]
BASE = S["url"].rstrip("/") + "/"
ROOT_PATH = urllib.parse.urlparse(BASE).path or "/"  # "/" on a domain, "/repo/" on GitHub Pages
TODAY = datetime.date.today().isoformat()
e = lambda s: html.escape(str(s or ""), quote=True)

# the menu and its links: tools/nav.py
import nav as site_nav
# Menengai-style ridge for the footer edge (REF-043): original SVG, two layers.
# the church's own emblem, cropped to its ring and resized, never redrawn (research/lcc-brand)
MARK = '<img class="brand-mark" src="assets/img/brand/lcc-emblem-160.webp" srcset="assets/img/brand/lcc-emblem-160.webp 160w, assets/img/brand/lcc-emblem-320.webp 320w" sizes="84px" width="160" height="160" alt="">'

CONTOUR = ('<svg viewBox="0 0 400 500" preserveAspectRatio="none" aria-hidden="true"><g fill="none" stroke="var(--snow)" stroke-width="1.2">'
           + "".join(f'<path d="M-20 {300+i*18} C 80 {250+i*14}, 160 {330+i*10}, 240 {280+i*16} S 380 {300+i*12}, 430 {270+i*18}"/>' for i in range(10))
           + '<circle cx="300" cy="120" r="46"/><circle cx="300" cy="120" r="30"/></g></svg>')


# ---- approved church photographs (content.json -> library; files in assets/photos)
PHOTOS = {p["slug"]: p for p in C.get("library", []) if p.get("approved") and p.get("src")}


def photo_url(slug, w=1280):
    """Smallest stored WebP at least w pixels wide (or the largest available)."""
    sizes = sorted((int(re.search(r"-(\d+)\.webp$", p.name).group(1)), p.name) for p in (ROOT / "assets/photos").glob(slug + "-*.webp"))
    return "assets/photos/" + next((n for z, n in sizes if z >= w), sizes[-1][1])


def photo_alt(slug):
    return PHOTOS[slug]["alt"]


def slot(name, w=1280):
    """Admin photo slot: an approved upload wins, otherwise the approved library photograph."""
    p = next(x for x in C["photos"] if x["slot"] == name)
    if p.get("approved") and str(p.get("src", "")).startswith("assets/uploads/"):
        return p["src"], p["desc"]
    return photo_url(p["slug"], w), photo_alt(p["slug"])


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"['’]", "", t.lower())).strip("-")


def ev_slug(ev):
    return f'event-{slugify(ev["title"])}.html'


KIND = {"sermon": "Message", "worship": "Worship", "conference": "Conference", "story": "Story",
        "service": "Sunday service", "praise": "Praise Express", "special": "Special service"}
import family_pages, more_pages, upgrade_pages, kings_page, rites_page, news_page, departments_landing
import recovery_gallery  # rehabilitation-programme.html: the Thursday class gallery
import prayer_page as _pr  # nights of prayer are kept once, in content.json "prayer", and shown on Events too
C["events"] += [_pr.as_event(x) for x in C["prayer"]["events"] if x.get("published") and x["date"] and not x.get("done")]
C["past_events"] += [dict(title=x["title"], when=_pr.long_date(x["date"]), category="Prayer", summary=x["text"], video=x.get("video", "")) for x in _pr.finished(C)]
UPCOMING = sorted((x for x in C["events"] if x["end"] >= TODAY), key=lambda x: x["start"])  # finished events drop off at build time
CONF_EV = next(x for x in C["events"] if x["slug"] == "cutting-edge-2027")
SUNDAY = [x for x in C["services"]["items"] if x["day"] == "Sunday"] if C["services"]["verified"] else []
SUN_LINE = " · ".join(f'{x["name"].replace(" Service", "")} {x["time"].split(" – ")[0]}' for x in SUNDAY) or "Worship services"
SUN_TEXT = ", ".join(f'{x["name"]} {x["time"]}' for x in SUNDAY[:-1]) + (f' and {SUNDAY[-1]["name"]} {SUNDAY[-1]["time"]}' if SUNDAY else "")


def ph(caption="Awaiting LCC-approved photo", cls=""):
    return f'<div class="ph {cls}" role="img" aria-label="Placeholder image: {e(caption)}">{CONTOUR}<span class="cap" aria-hidden="true">{e(caption)}</span></div>'


PASTOR_CSS = '\n<link rel="stylesheet" href="assets/css/pastor.css">'


def video_card(v, lazy=True, h="h3"):
    vid = e(v["id"])
    meta = " · ".join(x for x in [v.get("speaker"), KIND.get(v.get("category"), ""), v.get("published")] if x)
    return (f'<figure class="video" data-cat="{e(v.get("category"))}" data-title="{e((v["title"]+" "+v.get("speaker","")).lower())}">'
            f'<div class="frame"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="{"lazy" if lazy else "eager"}" decoding="async">'
            f'<button class="play" type="button" data-yt="{vid}" aria-label="Play video: {e(v["title"])}"></button></div>'
            f'<figcaption><b>{e(v["title"])}</b><small>{e(meta)}</small></figcaption></figure>')


def vids(ids):
    by = {v["id"]: v for v in C["videos"]}
    return [by[i] for i in ids if i in by]


def fmt_range(a, b):
    da, db = datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)
    if a == b:
        return f"{da:%a} {da.day} {da:%b %Y}"
    return f"{da.day} {da:%b} – {db.day} {db:%b %Y}"


def event_row(ev):
    d = datetime.date.fromisoformat(ev["start"])
    ext = f' <a class="btn btn-clay" href="{e(ev["external"])}" rel="noopener" target="_blank">Register<span class="sr-only"> (opens official conference site)</span></a>' if ev.get("external") else ""
    return (f'<article class="event"><div class="date">{d.day}<small>{d:%b %Y}</small></div>'
            f'<div><h3><a href="{e(ev.get("url","#"))}">{e(ev["title"])}</a></h3><p class="muted mt0">{e(fmt_range(ev["start"], ev["end"]))} · {e(ev["place"])}</p><p class="mt0">{e(ev["summary"])}</p></div>'
            f'<div>{ext}</div></article>')


def sunday_band():
    """The church's Sunday on the homepage: every service in the shared list, with Youth Ablaze given its own picture."""
    t = lambda x: x["time"].split(" – ")
    main = "".join(f'<li><h3>{e(x["name"])}</h3><p><b>{e(t(x)[0].split(" ")[0])}</b><span>{e(t(x)[0].split(" ")[1])} to {e(t(x)[1])}</span></p></li>' for x in SUNDAY if x["name"] != "Youth Ablaze")
    y = next((x for x in SUNDAY if x["name"] == "Youth Ablaze"), None)
    ya = (f'<a class="hs-y" href="youth-ablaze.html"><img src="assets/img/six/youth-dance-1500.webp" srcset="assets/img/six/youth-dance-760.webp 760w, assets/img/six/youth-dance-1500.webp 1500w" sizes="(max-width:760px) 100vw, 40vw" width="1500" height="1000" alt="" loading="lazy" decoding="async">'
          f'<span class="hs-t"><strong>Youth Ablaze</strong><b>{e(y["time"])}</b><span>Every Sunday, for young people <span aria-hidden="true">→</span></span></span></a>') if y else ""
    return f'<section class="hs" aria-labelledby="hs-h"><h2 id="hs-h">Every <em>Sunday</em></h2><ol>{main}<li class="hs-li">{ya}</li></ol></section>'


def pastoral_welcome():
    """Immediately under the homepage hero: the one existing photograph of both pastors together, held as a
    featured portrait with a gold divider and a small vertical mark, with the welcome the church approved.
    Not presented as a quotation. Record: research/welcome-to-church/."""
    return ('<section class="hw" aria-labelledby="hw-h">'
            '<div class="hw-in"><figure class="hw-fig"><img src="assets/img/leaders/elijah-mary-portrait-894.webp" srcset="assets/img/leaders/elijah-mary-portrait-480.webp 480w, assets/img/leaders/elijah-mary-portrait-894.webp 894w" sizes="(max-width:760px) 62vw, (max-width:1180px) 30vw, 22vw" width="894" height="1091" alt="Rev. Elijah Mwangi and Rev. Mary Maina, the pastors of Life Celebration Centre" loading="lazy" decoding="async"></figure>'
            '<div class="hw-t"><span class="hw-mark" aria-hidden="true">Life Celebration Centre</span><span class="hw-div" aria-hidden="true"></span>'
            '<h2 id="hw-h">A place for you. <em>A family to belong to.</em></h2>'
            '<p>Welcome to Life Celebration Centre. Whether you are joining us for the first time or returning home, we are delighted to welcome you into our church family. We look forward to worshipping, growing and walking together in faith.</p>'
            '<p class="hw-by">Rev. Elijah &amp; Rev. Mary</p></div></div></section>')


def services_html():
    sv = C["services"]
    items = "".join(f'<div class="card"><span class="kind">{e(i["day"])}</span><h3>{e(i["name"])}</h3><p class="mt0"><b>{e(i["time"])}</b>{" <span class=tbc>To be confirmed</span>" if not sv["verified"] else ""}</p><p class="muted">{e(i["detail"])}</p></div>' for i in sv["items"])
    note = "" if sv["verified"] else f'<div class="notice"><b>Service times are being confirmed</b>{e(sv["note"])}</div>'
    return f'<div class="cards" data-cms="services">{items}</div>{note}'


def notice_html():
    n = C.get("notice", {})
    if not n.get("show"):
        return ""
    return f'<aside class="noticebar" aria-label="Announcement" data-cms="notice"><a href="{e(n["link"])}">{e(n["text"])} →</a></aside>'


def jsonld_org():
    return {"@context": "https://schema.org", "@type": ["Church", "PlaceOfWorship"], "@id": BASE + "#church",
            "name": S["org"], "alternateName": [S["name"], S["short"]], "url": BASE, "telephone": CT["phone_intl"],
            "email": CT["email"], "slogan": S["vision"], "description": S["mission"],
            "address": {"@type": "PostalAddress", "streetAddress": CT["street"], "addressLocality": CT["city"], "addressCountry": CT["country"], "postOfficeBoxNumber": "2758-20100"},
            "sameAs": [SO["youtube"], SO["facebook"], SO["instagram"]],
            "image": BASE + photo_url("conquerors-entrance"),
            "employee": [{"@type": "Person", "name": "Rev. Elijah Mwangi", "jobTitle": "Lead Pastor", "image": BASE + photo_url("rev-elijah-mwangi", 600)}]}


def site_footer():
    """The closing spread on every page: the circle photograph on one side, the church's details on the other.
    Record: research/story-footer/. The words sit in fractions of the photograph, so they stay inside the ring of people."""
    ext, tab = 'rel="noopener" target="_blank"', '<span class="sr-only"> (opens in a new tab)</span>'
    maps = "https://www.google.com/maps/search/?api=1&amp;query=" + e(CT["maps_query"]).replace(" ", "+")
    pic = "assets/img/footer/circle"
    one, two, rest = S["vision_short"].split(" ", 2)
    street, area = CT["street"].split(", ", 1)
    ICONS = {
        "YouTube": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.4 3.5 12 3.5 12 3.5s-7.4 0-9.4.6A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c2 .6 9.4.6 9.4.6s7.4 0 9.4-.6a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8ZM9.6 15.6V8.4l6.3 3.6-6.3 3.6Z"/></svg>',
        "Facebook": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.4h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12Z"/></svg>',
        "Instagram": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M12 2.2c3.2 0 3.6 0 4.9.1 1.2.05 2.2.25 2.7.5 .7.3 1.2.6 1.7 1.1.5.5.9 1 1.1 1.7.2.5.4 1.5.5 2.7.1 1.3.1 1.7.1 4.9s0 3.6-.1 4.9c-.05 1.2-.25 2.2-.5 2.7-.3.7-.6 1.2-1.1 1.7-.5.5-1 .9-1.7 1.1-.5.2-1.5.4-2.7.5-1.3.1-1.7.1-4.9.1s-3.6 0-4.9-.1c-1.2-.05-2.2-.25-2.7-.5-.7-.3-1.2-.6-1.7-1.1-.5-.5-.9-1-1.1-1.7-.2-.5-.4-1.5-.5-2.7C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.9c.05-1.2.25-2.2.5-2.7.3-.7.6-1.2 1.1-1.7.5-.5 1-.9 1.7-1.1.5-.2 1.5-.4 2.7-.5C8.4 2.2 8.8 2.2 12 2.2Zm0 1.8c-3.1 0-3.5 0-4.7.1-1 .05-1.6.2-2 .35-.5.2-.85.4-1.2.8-.4.35-.6.7-.8 1.2-.15.4-.3 1-.35 2C2.9 9.5 2.9 9.9 2.9 13s0 3.5.1 4.7c.05 1 .2 1.6.35 2 .2.5.4.85.8 1.2.35.4.7.6 1.2.8.4.15 1 .3 2 .35 1.2.1 1.6.1 4.7.1s3.5 0 4.7-.1c1-.05 1.6-.2 2-.35.5-.2.85-.4 1.2-.8.4-.35.6-.7.8-1.2.15-.4.3-1 .35-2 .1-1.2.1-1.6.1-4.7s0-3.5-.1-4.7c-.05-1-.2-1.6-.35-2-.2-.5-.4-.85-.8-1.2-.35-.4-.7-.6-1.2-.8-.4-.15-1-.3-2-.35C15.5 4 15.1 4 12 4Zm0 3.4a4.6 4.6 0 1 1 0 9.2 4.6 4.6 0 0 1 0-9.2Zm0 1.8a2.8 2.8 0 1 0 0 5.6 2.8 2.8 0 0 0 0-5.6Zm4.8-2a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2Z"/></svg>',
    }
    follow = "".join(f'<li><a href="{e(u)}" {ext}>{ICONS.get(n, "")}<span>{n}</span>{tab}</a></li>' for n, u in (("YouTube", SO["youtube"]), ("Facebook", SO["facebook"]), ("Instagram", SO["instagram"]), ("Cutting Edge Conference", C["conference"]["site"])))
    reach = "".join(f'<a href="{href}">{label}</a>' for label, href in (("Plan your visit", "visit.html"), ("Explore ministries", "ministries.html"), ("Watch live", watch_live.URL), ("Find a Home Church", "home-churches.html")))
    return f"""<footer class="site-footer fz">
 <div class="fz-photo"><div class="fz-plate"><img src="{pic}-1280.webp" srcset="{pic}-800.webp 800w, {pic}-1280.webp 1280w, {pic}-1920.webp 1920w" sizes="(max-width: 760px) 124vw, (max-width: 1080px) 100vw, 75vw" width="1920" height="1280" loading="lazy" decoding="async" alt="Seen from above, LCC members stand hand in hand in one large circle on a green field">
  <h2><span>{e(one)}</span> <span>{e(two)}</span> <em>{e(rest)}</em></h2></div></div>
 <div class="fz-in">
  <div class="fz-id"><a href="./" aria-label="Life Celebration Centre home"><img src="assets/img/brand/lcc-emblem-320.webp" width="320" height="320" alt="" loading="lazy" decoding="async"></a><p>{e(S['org'])}</p></div>
  <section class="fz-pray" aria-labelledby="fz-p"><h3 id="fz-p">How can we pray with you?</h3><p><a class="btn fz-gold" href="testimonies.html#prayer">Send a prayer request</a><a class="btn btn-ghost-light" href="testimonies.html#share">Share a testimony</a></p>
   <p class="fz-reach"><span class="sr-only">We&rsquo;d love to connect &mdash; </span>{reach}</p></section>
  <div class="fz-two">
   <section aria-labelledby="fz-v"><h3 id="fz-v">Visit</h3><address>{e(street)}, {e(area)}<br>{e(CT['city'])}, Kenya<br>{e(CT['postal'])}</address><p class="fz-links"><a href="{maps}" {ext}>Open in Google Maps{tab}</a><br><a href="services.html">Service times</a></p></section>
   <section aria-labelledby="fz-c"><h3 id="fz-c">Contact</h3><a class="fz-tel" href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a><br><a href="mailto:{e(CT['email'])}">{e(CT['email'])}</a></section>
  </div>
  <section class="fz-follow" aria-labelledby="fz-f"><h3 id="fz-f">Follow LCC</h3><p class="fz-fp">Stay connected with our church family: messages, worship and what's coming up.</p><ul>{follow}</ul></section>
 </div>
{network()} <div class="fz-end"><p>© {datetime.date.today().year} {e(S['org'])}. All rights reserved.</p><nav aria-label="More pages"><a href="privacy.html">Privacy</a><a href="news.html">News &amp; gallery</a><a href="testimonies.html">Testimonies</a><a href="leadership.html">Leadership</a></nav></div>
</footer>"""


NETWORK = (  # organisations the leadership asked the site to point to; each one verified, see LCC_ORGANISATION_LINKS.md
    ("Visit Turk-Reef", "https://greatturkreefhotel.co.ke/", "The Great Turk Reef Hotel, Lodwar"),
)


def network():
    links = "".join(f'<a href="{e(u)}" target="_blank" rel="noopener" title="{e(t)}">{e(n)}<span class="sr-only"> ({e(t)}, opens in a new tab)</span><span aria-hidden="true"> &#8599;</span></a>' for n, u, t in NETWORK)
    return (f' <section class="fz-net" aria-labelledby="fz-n"><h3 id="fz-n">Our network</h3>'
            f'<p>Organisations and initiatives connected to our wider leadership and community.</p><p class="fz-net-l">{links}</p></section>\n')


def pre_footer():
    return (f'<section class="pre-foot"><div class="wrap"><span class="eyebrow">Come as you are</span>'
            f'<h2>Let\'s meet <em>in person.</em></h2><p>{e("Sundays at LCC: " + SUN_TEXT + "." if SUN_TEXT else "Everything you need for a first Sunday at Life Celebration Centre, Nakuru.")}</p>'
            f'<p class="pre-foot-cta"><a class="btn btn-sun" href="visit.html">Plan your visit</a>'
            f'<a class="btn btn-ghost-light" href="{watch_live.URL}">Watch live</a></p></div></section>')


DEVOTION_CSS = '\n<link rel="stylesheet" href="assets/css/devotion.css">'
DEVOTION_JS = '\n<script src="assets/js/devotion.js" defer></script>'
ABOUT_CSS = '\n<link rel="stylesheet" href="assets/css/about.css">'
ABOUT_JS = '\n<script src="assets/js/about.js" defer></script>'
STAGE_CSS = '\n<link rel="stylesheet" href="assets/css/stage.css">'
STAGE_JS = '\n<script src="assets/js/stage.js" defer></script>'
SERMON_CSS = '\n<link rel="stylesheet" href="assets/css/sermons.css">'
SERMON_JS = '\n<script src="assets/js/sermons.js" defer></script>'
GIVE_CSS = '\n<link rel="stylesheet" href="assets/css/give.css">'
GIVE_JS = '\n<script src="assets/js/give.js" defer></script>'
FOUND_JS = '<script src="assets/js/found.js" defer></script>'
STORY_CSS = '\n<link rel="stylesheet" href="assets/css/story.css">'
STUDIO_CSS = '\n<link rel="stylesheet" href="assets/css/studio.css">'
STUDIO_JS = '\n<script src="assets/js/studio.js" defer></script>'
COLOUR_CSS = '\n<link rel="stylesheet" href="assets/css/colour.css">'
SERVE_CSS = '\n<link rel="stylesheet" href="assets/css/serve.css">'
SERVE_JS = '\n<script src="assets/js/serve.js" defer></script>'
STORY_JS = '\n<script src="assets/js/story.js" defer></script>'


def page(slug, title, desc, body, current=None, extra_ld=None, hero_img=None):
    canon = BASE if slug == "index.html" else BASE + slug
    full_title = title if slug == "index.html" else f"{title} | {S['name']} (LCC) Nakuru"
    lds = [jsonld_org()] + (extra_ld or [])
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    og_img = hero_img or BASE + "assets/img/og-image.png"
    return f"""<!doctype html>
<html lang="en-KE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#060555">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(S['org'])}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="{S['locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/img/brand/lcc-icon-64.png" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="assets/img/brand/lcc-icon-192.png">
<link rel="preload" href="assets/fonts/fraunces-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-tight-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css">{STORY_CSS if 'class="st ' in body else ""}{news_page.CSS if 'class="st jr ' in body else ""}{STUDIO_CSS if 'class="sd ' in body else ""}{SERVE_CSS if 'class="sv ' in body else ""}{homes_page.CSS if 'class="hm"' in body else ""}{departments_landing.CSS if 'class="sv sv-dep dn"' in body else ""}
<link rel="stylesheet" href="assets/css/{"home" if slug == "index.html" else "found"}.css">
<link rel="stylesheet" href="assets/css/nav.css">{ABOUT_CSS if 'class="fd ah"' in body or 'class="fd rb"' in body else ""}{fellowship_page.CSS if 'class="hcx"' in body else ""}{watch_live.CSS if 'class="wl-now' in body else ""}{SERMON_CSS if slug == "sermons.html" else ""}{STAGE_CSS if 'class="es"' in body else ""}{mission_page.CSS if 'class="mi"' in body else ""}{GIVE_CSS if 'class="gp"' in body else ""}{momentum_page.CSS if 'class="sv sv-mo mt"' in body else ""}{kings_page.CSS if 'class="sv kc"' in body else ""}{rites_page.CSS if 'class="sv rt"' in body else ""}{conference_page.CSS if 'class="sv ce"' in body else ""}{PASTOR_CSS if 'class="lpz"' in body else ""}{support.CSS if 'class="sp ' in body else ""}{upgrade_pages.CSS if ' up up-' in body or 'class="up ' in body else ""}{destiny_page.CSS if ' up-cod ' in body else ""}{truth_page.CSS if ' tt">' in body else ""}{COLOUR_CSS if slug != 'index.html' else ""}{DEVOTION_CSS if 'class="dv' in body else ""}{recovery_gallery.CSS if 'data-rhg' in body else ""}
<link rel="stylesheet" href="assets/css/read.css">
<script>document.documentElement.classList.add('js')</script>
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{notice_html()}
<header class="site-header">
 <div class="wrap">
  <a class="brand" href="./">{MARK}<span><b>{e(S['name'])}</b><small>Deliverance Church · Nakuru</small></span><span class="sr-only"> home</span></a>
  <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
  <nav class="nv" id="site-nav" aria-label="Main" data-shape="circle" data-pic="assets/img/serve/d-embrace-700.webp">
   {site_nav.build(slug, current, watch_live.URL, e(CT['phone_intl']), e(CT['phone']), e(CT['email']))}
  </nav>
 </div>
</header>
<main id="main" tabindex="-1">
{body}
</main>
{"" if current in ("visit.html", "watch.html", "loop.html", "sermons.html", "leadership.html", "about.html", "give.html") or slug in ("daily-devotion.html", "home-churches.html") or 'class="sv ' in body or 'class="st jr ' in body else pre_footer()}
{site_footer()}
<script src="assets/js/site.js" defer></script>
<script src="assets/js/nav.js" defer></script>{fellowship_page.JS if 'class="hcx"' in body else ""}{STORY_JS if 'class="st ' in body else ""}{news_page.JS if 'class="st jr ' in body else ""}{STUDIO_JS if 'class="sd ' in body else ""}{SERVE_JS if 'class="sv ' in body else ""}{homes_page.JS if 'class="hm"' in body else ""}{departments_landing.JS if 'class="sv sv-dep dn"' in body else ""}{FOUND_JS if 'class="fd ' in body else ""}{ABOUT_JS if 'class="fd ah"' in body or 'class="fd rb"' in body else ""}{SERMON_JS if 'data-sermons' in body else ""}{mission_page.JS if 'class="mi"' in body else ""}{STAGE_JS if 'class="es"' in body else ""}{GIVE_JS if 'class="gp"' in body else ""}{kings_page.JS if 'class="sv kc"' in body else ""}{rites_page.JS if 'class="sv rt"' in body else ""}{upgrade_pages.JS if ' up up-' in body or 'class="up ' in body else ""}{destiny_page.JS if ' up-cod ' in body else ""}{truth_page.JS if ' tt">' in body else ""}{DEVOTION_JS if 'class="dv' in body else ""}{recovery_gallery.JS if 'data-rhg' in body else ""}
</body>
</html>
"""


# ---------------------------------------------------------------- homepage hero
# Visual blueprint: Pinterest pin 431993789276963830 ("Welcome to church" motion graphic).
# See docs/design-references/lcc-homepage-hero/design-audit.md. Photos: Pexels licence, sources in that folder.

def welcome_hero():
    """Homepage welcome, inside the two bands of the LCC emblem's ring (the original of 28 December 2026; record: research/hero-logo-line/RECORD.md). The words sit in the light of the hall's own ceiling, so the photograph needs no overlay.
    Record: research/welcome-to-church/."""
    d = "assets/img/events/sanctuary-service"
    # the original moving strip (19 to 24 December 2026), brought back as it was. Record: research/welcome-strip/RECORD.md
    marquee = " · ".join(["TRANSFORMING NATIONS FOR CHRIST", "LIFE CELEBRATION CENTRE", "GENERAL KARIBA STREET, NAKURU"])
    return f"""<section class="wc" aria-labelledby="welcome-h">
 <img class="wc-pic" src="{d}-1400.webp" srcset="{d}-800.webp 800w, {d}-1400.webp 1400w, {d}-2000.webp 2000w" sizes="(max-width:760px) 740px, 100vw" width="2000" height="1333" fetchpriority="high" alt="A Sunday service at LCC, seen from the back of the hall: the congregation stands facing the choir and a white cross">
 {studio_pages.welcome_ring()}
 <div class="wc-in">
  <h1 id="welcome-h" class="wc-h"><span class="wc-l1"><span class="wc-w">Welcome</span> <span class="wc-o">Home</span></span><span class="wc-l2">to Life Celebrants<span class="sr-only">, Life Celebration Centre, Nakuru</span></span></h1>
  <p>There is room for you at Life Celebration Centre, on General Kariba Street in Nakuru.</p>
  <div class="wc-act"><a class="btn btn-clay" href="visit.html">Plan your visit</a><a class="wc-link" href="sermons.html">Watch a message</a></div>
 </div>
 <div class="welcome-marquee" aria-hidden="true"><div><span>{marquee} · </span><span>{marquee} · </span><span>{marquee} · </span><span>{marquee} · </span></div></div>
</section>
"""


# ---------------------------------------------------------------- pages
P = {}

# The Loop: one stage, four movements, always turning. Photographs are LCC's own; use confirmed by the client on 24 Dec 2026.
LOOP = [
    {"k": "encounter", "t": "Encounter God", "ref": "Psalm 95:6 · John 4:24",
     "x": "Our Sunday services, Praise Express and nights of prayer: we gather to worship, to pray and to hear God’s Word. Come as you are and meet with Him.",
     "alt": ["A woman lifts both hands in praise among the LCC congregation", "The congregation gathers before the stage and cross at LCC", "A worshipper raises her hands with eyes closed", "Rev. Elijah Mwangi preaching at LCC", "A young woman prays with folded hands", "Two young women sing and clap in worship"],
     "ic": '<path d="M32 8v32M23 17h18"/><path d="M27 56V45c0-3-1-5-3-7l-6-6c-2-2-5 0-4 3l5 8M14 35V24c0-3-4-3-4 0v17c0 4 2 6 4 8l4 7"/><path d="M37 56V45c0-3 1-5 3-7l6-6c2-2 5 0 4 3l-5 8M50 35V24c0-3 4-3 4 0v17c0 4-2 6-4 8l-4 7"/>'},
    {"k": "grow", "t": "Grow in Christ", "ref": "Colossians 2:6–7 · Acts 2:42",
     "x": "Faith grows deeper together. Through Bible teaching, baptism, youth gatherings and time with one another after the service, we put down roots in Christ.",
     "alt": ["Young people sit in a circle under the trees, listening to a leader", "Two ministers baptise a believer at LCC", "Two women smile together after the service, Bible in hand", "Two church members embrace in the courtyard", "A woman reads in the church grounds", "Women take notes from the Bible during a service"],
     "ic": '<path d="M34 36V14"/><path d="M34 16c-3-3-3-7 0-10 3 3 3 7 0 10zM34 25c-1-5-5-7-10-7 0 5 4 8 10 7zM34 25c1-5 5-7 10-7 0 5-4 8-10 7zM34 34c-1-4-5-6-9-6 0 4 4 7 9 6zM34 34c1-4 5-6 9-6 0 4-4 7-9 6z"/><path d="M6 42h8v14H6zM14 45c5-4 10-4 14-1h9c5 0 5 6 0 6h-8M41 47l11-6c4-2 7 2 4 5L43 56c-2 1-4 2-6 2-8 0-15-1-23-4"/>'},
    {"k": "serve", "t": "Serve in Ministry", "ref": "Ephesians 4:11–12 · Romans 12:6",
     "x": "God has placed a gift in your hands. In worship, in welcome, behind the camera or beside a serving table, there is a place for you to minister to God and to people.",
     "alt": ["The choir sings in patterned robes on the LCC stage", "Volunteers in aprons serve at a table after the service", "Singers in white lead worship", "A worship leader sings with a hand on her heart", "Two members of the media team at work outdoors", "A volunteer serves refreshments in the courtyard"],
     "ic": '<circle cx="32" cy="35" r="6"/><path d="M20 58v-5c0-5 4-9 9-9h6c5 0 9 4 9 9v5"/><circle cx="17" cy="25" r="5"/><path d="M7 47v-4c0-5 4-9 9-9 2 0 4 1 5 2"/><circle cx="47" cy="25" r="5"/><path d="M57 47v-4c0-5-4-9-9-9-2 0-4 1-5 2"/><path d="M32 21c-5-3-8-6-8-9 0-4 5-6 8-2 3-4 8-2 8 2 0 3-3 6-8 9z"/>'},
    {"k": "transform", "t": "Transform Our World", "ref": "Luke 4:18 · Matthew 28:19–20",
     "x": "What God does in us is meant to reach others. From our mobile stage to the Cutting Edge Conference, we carry the good news beyond the church walls, transforming nations for Christ.",
     "alt": ["Church members dance beside the LCC mobile stage during an outreach", "Singers lead worship from the Life Celebration Centre mobile stage", "Young adults praise God outdoors during an outreach", "A minister preaches outdoors from the mobile stage", "The LCC mobile stage truck set up at the roadside", "Church members clap and sing at an outdoor outreach"],
     "ic": '<circle cx="30" cy="34" r="19"/><path d="M11 34h38M30 15c-11 11-11 27 0 38M30 15c11 11 11 27 0 38M14 24h32M14 44h32"/><path d="M53 19c-4-3-6-5-6-7 0-3 4-5 6-2 2-3 6-1 6 2 0 2-2 4-6 7z"/>'},
]
# The message over the Loop, on the home page, About and the ring of loop.html. Sources and reasons: research/loop-love/REPORT.md.
# LOOP above still feeds the four long sections of loop.html; LOOP_LOVE holds the words, the seven steps and the photographs of the turning stage.
LOOP_HEAD = "Love God. <em>Love People.</em>"
LOOP_SUB = "A shepherd left ninety-nine sheep to find the one that was lost. That is how God loves you. In the Loop we learn to love Him back, and to go out for others."
LOOP_REF = "Luke 15:4–7"
LOOP_LOVE = {
    "encounter": ("Attend", "Love for God begins with meeting Him. Come as you are, on a Sunday or to a night of prayer. Worship, hear His Word, and find that He was already looking for you.",
        {3: ("encounter-3b", "Two church members bow their heads in prayer during a service")}),
    "grow": ("Connect · Belong · Grow", "Stay after the service and let strangers become family. Through Bible teaching, prayer and baptism, we grow in Christ together.",
        {5: ("grow-5b", "Two women shake hands and laugh in the church courtyard")}),
    "serve": ("Serve · Lead", "Loving God turns us towards people. Sing, welcome, film or pour the tea: we help you use the gift God gave you, and grow to lead others.",
        {3: ("serve-3b", "A leader in a blue vest directs the LCC outreach team")}),
    "transform": ("Reach out · Bring others", "The shepherd went out, and so do we: door to door, to markets and schools, with our mobile stage. One is found, and heaven rejoices.",
        # photograph 5 is the place kept for the church's own Probox; see the report
        {3: ("transform-3b", "An LCC member stops to talk with a motorbike rider during the Rongai mission"), 6: ("transform-6b", "An LCC member and a market trader stand together, smiling, in Rongai")}),
}


def loop_svg(ic):
    return f'<svg viewBox="0 0 64 64" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{ic}</g></svg>'


def loop_img(s, n, sizes, eager=False, cls="lp-ph"):
    big, small = (960, 480) if n < 3 else (640, 320) if n < 5 else (480, 240)
    f, alt = LOOP_LOVE[s["k"]][2].get(n, (f"{s['k']}-{n}", s["alt"][n - 1]))
    u = f"assets/img/loop/{f}"
    return f'<figure class="{cls}"><img src="{u}-{small}.webp" srcset="{u}-{small}.webp {small}w, {u}-{big}.webp {big}w" sizes="{sizes}" alt="{e(alt)}" width="{big}" height="{big}" loading="{"eager" if eager else "lazy"}" decoding="async"></figure>'


def loop_section(h="h2", eager=False, cta=("loop.html", "Experience the Loop")):
    items, sub = "", "h2" if h == "h1" else "h3"
    for i, s in enumerate(LOOP):
        back = "".join(loop_img(s, n, "(max-width: 719px) 55vw, 23vw", eager and i == 0) for n in (1, 2))
        front = "".join(loop_img(s, n, "(max-width: 719px) 31vw, 15vw", eager and i == 0) for n in (3, 4, 5, 6))
        items += f'<li class="lp-item{" on" if i == 0 else ""}"><div class="lp-back">{back}</div><div class="lp-front">{front}</div><div class="lp-copy">{loop_svg(s["ic"])}<{sub} class="lp-t">{e(s["t"])}</{sub}><p class="lp-ref">{e(LOOP_LOVE[s["k"]][0])}</p><p>{e(LOOP_LOVE[s["k"]][1])}</p></div></li>'
    return f"""<section class="lp" aria-labelledby="lp-h" data-loop data-at="0">
 <div class="lp-intro"><{h} id="lp-h">{LOOP_HEAD}</{h}><p>{e(LOOP_SUB)} <cite>{LOOP_REF}</cite></p></div>
 <div class="lp-stage">
  <ul class="lp-items">{items}</ul>
  <div class="lp-foot"><a class="lp-btn" href="{cta[0]}">{e(cta[1])}</a>
   <div class="lp-meter"><i class="on" aria-hidden="true"></i><i aria-hidden="true"></i><i aria-hidden="true"></i><i aria-hidden="true"></i><button class="lp-hold" type="button" aria-label="Pause the Loop" aria-pressed="false"><svg class="pause" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2h3.5v12H3zM9.5 2H13v12H9.5z"/></svg><svg class="play" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2l9 6-9 6z"/></svg></button></div></div>
 </div>
</section>"""

MSGS = [{**v, "title": v["title"].split(" · ")[0]} for v in sermon_page.sundays(sermon_page.order(C["videos"]))]
conf = C["conference"]

# ---- testimonies: see tools/testimonies_page.py (approved records only, no sample stories)
import testimonies_page
import prayer_page

P["index.html"] = page("index.html", f"{S['name']} (LCC) Nakuru — Deliverance Church International",
    "Deliverance Church International – Life Celebration Centre (LCC) on General Kariba Street, Nakuru. Transforming Nations for Christ. Plan your visit, watch sermons and join the Cutting Edge Conference.",
f"""
{welcome_hero()}
{pastoral_welcome()}
<div class="wrap">
 <div class="statbar" aria-label="LCC at a glance">
  <div><b>Sundays</b><small>{e(SUN_LINE)}</small><a href="services.html">Service times →</a></div>
  <div><b>Freehold</b><small>General Kariba Street, Nakuru</small><a href="visit.html#find-us">Directions →</a></div>
  <div><b>Live</b><small>First and Second Service, on YouTube</small><a href="watch.html">Watch online →</a></div>
  <div><b>30.03.27</b><small>Cutting Edge Conference</small><a href="conference.html">Conference →</a></div>
  <div><b>Prayer</b><small>Join us in prayer and experience the power of praying together.</small><a href="testimonies.html">Pray With Us →</a></div>
 </div>
</div>
{sunday_band()}

<section class="begin" aria-labelledby="begin-h">
 <div class="wrap">
  <h2 id="begin-h" class="begin-h"><span class="begin-s">Where would</span> <span class="pill" style="background-image:url(assets/img/hero/lcc-06.webp)" aria-hidden="true"></span> you like <span class="pill" style="background-image:url(assets/img/hero/lcc-01.webp)" aria-hidden="true"></span> <em>to begin?</em></h2>
  <div class="begin-foot"><a class="oval" href="visit.html">New here?</a><p>Sundays at General Kariba Street, Freehold, Nakuru · <a href="visit.html">Plan your visit</a></p></div>
 </div>
 <div class="blocks">
  <a class="block b-slate" href="visit.html"><b>I’m new and want to visit</b><span>Plan your visit</span></a>
  <a class="block b-clay" href="contact.html#prayer"><b>Pray with me</b><span>Send a private request</span></a>
  <a class="block b-red" href="ministries.html"><b>Serve and belong</b><span>Explore ministries</span></a>
  <a class="block b-ochre" href="give.html"><b>I want to give</b><span>Ways to give</span></a>
 </div>
</section>

{loop_section()}

<section class="sec band-night watch-band" aria-labelledby="watch-h">
 <div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">Watch &amp; worship</span><h2 id="watch-h">Latest messages from LCC</h2></div><a class="btn btn-ghost-light" href="sermons.html">All sermons &amp; worship</a></div>
  {sermon_page.band(C)}
 </div>
</section>

{testimonies_page.home(C)}

{mission_page.body(C)}

<section class="lpz" aria-labelledby="pastor-h"><div class="lpz-in"><figure><img src="assets/img/leaders/elijah-mary-portrait-894.webp" srcset="assets/img/leaders/elijah-mary-portrait-480.webp 480w, assets/img/leaders/elijah-mary-portrait-894.webp 894w" sizes="(max-width:760px) 62vw, 450px" width="894" height="1091" alt="Rev. Elijah Mwangi seated, with his wife Mary Mwangi beside him" loading="lazy" decoding="async"></figure>
 <div class="lpz-t"><p class="lpz-r">Lead Pastor, Life Celebration Centre</p><h2 id="pastor-h">Rev. Elijah <em>Mwangi</em></h2><p class="lpz-p">Rev. Elijah Mwangi leads Life Celebration Centre, serving the church through biblical teaching, spiritual leadership and a heart for seeing lives transformed by Christ.</p><p class="lpz-a"><a class="btn btn-sun" href="leadership.html">Meet our leadership</a><a href="sermons.html">Watch his messages</a></p></div></div></section>

{fellowship_page.body()}

{event_stage.stage()}

<section class="home-news" aria-labelledby="news-h"><div class="wrap home-news-in">
 <h2 id="news-h"><span>News &amp;</span> gallery</h2>
 <ol>{''.join([f'<li><a href="news.html#{e(n["slug"])}"><small>{e(n["date"])}</small>{e(n["title"])}</a></li>' for n in C['news'] if n.get('link') != 'conference.html'][:3])}</ol>
 <a class="btn" href="news.html#gallery">See the gallery</a>
</div></section>
""", current=None)

P["about.html"] = page("about.html", "About LCC", "About Deliverance Church International – Life Celebration Centre, Nakuru: our vision, mission and what we believe.",
f"""
<div class="ad">
{about_page.hero(C)}

<div id="story">{found_pages.history()}</div>

{found_pages.road(C)}

{studio_pages.anatomy()}

{found_pages.four()}

{found_pages.values(S["values"])}

{about_page.leaders()}

{about_page.ribbon()}
{about_page.life()}

{story_pages.family(C['about']['family'], photo_url, photo_alt)}

{about_page.moment()}

{about_page.join(C)}
</div>
""", current="about.html")

def initials(n):
    w = [x for x in n.replace(".", "").split() if x not in ("Rev", "Bishop")]
    return "".join(x[0] for x in w[:2])


P["leadership.html"] = page("leadership.html", "Meet our leadership", "Meet the pastors who lead, preach and teach at Life Celebration Centre (LCC) Nakuru, led by Lead Pastor Rev. Elijah Mwangi, and find your place in its departments, ministries and small groups.",
    found_pages.leadership(C, video_card, departments_page.TEAMS, prayer_page.when(C, "home-churches"), church_parts.PHONES[0][1]), current="leadership.html")

LOOP_MORE = {
    "encounter": ("A crowd of worshippers raises hands in praise at LCC", "A woman worships with arms wide open",
        "Everything begins with meeting God. Our worship, our prayer and our preaching all have one aim: that people would be brought to Christ and know Him for themselves.",
        [("Sunday services", "First Service 7:30 am, Second Service 10:00 am, Youth Ablaze 1:00 pm"), ("Praise Express", "A full service of praise, held every few months"), ("Kesha", "Nights of prayer, with the Crossover Kesha every 31 December")], ("visit.html", "Plan your visit")),
    "grow": ("Six women from LCC stand arm in arm outside the church", "Young adults share a meal on the grass",
        "No one is meant to follow Jesus alone. We open the Bible together, pray for one another and stay long enough to become friends, so that faith can take root and hold.",
        [("Bible teaching", "Messages from our services, free to watch again"), ("Connection Time", "Fellowship in the courtyard after the service"), ("Youth Ablaze", "Young people meet every Sunday, 1:00 pm – 2:30 pm")], ("sermons.html", "Watch the messages")),
    "serve": ("Singers in white and bright skirts lead worship at LCC", "A singer in a red bow tie leads a song at Praise Express",
        "Our mission is to equip people for ministry to God and to one another. You do not need a title to begin: bring what you have, and grow as you give it.",
        [("Praise and worship", "Serve with One Accord Ministers"), ("Leaders’ Summit", "Teaching sessions for leaders, last held in 2026"), ("On Sundays", "Ask the welcome team where help is needed")], ("ministries.html", "Explore our ministries")),
    "transform": ("Church members line up in front of the LCC mobile stage during an outreach", "Ministers speak from the Life Celebration Centre mobile stage",
        "Changed people change places. The faith we celebrate on Sunday is carried into homes, workplaces, the streets of our city and the nations, until the whole world hears.",
        [("Outreach", "Worship and preaching from our mobile stage"), ("Cutting Edge Conference", "30 March to 4 April 2027: six days of evangelism, teaching and preaching"), ("Our vision", "Church of Choice Transforming Nations for Christ")], ("conference.html", "See the conference")),
}


P["loop.html"] = page("loop.html", "The Loop", "The Loop at Life Celebration Centre, Nakuru: encounter God, grow in Christ, serve in ministry and transform our world.",
f"""
{loop_page.ring(LOOP_HEAD, LOOP_SUB, LOOP_REF)}
{loop_page.journey(LOOP, LOOP_MORE, loop_svg, S["mission"], SUNDAY, next(v for v in C["videos"] if v["id"] == "I-Zw0aavDF4"))}
""", current="loop.html")


P["ministries.html"] = page("ministries.html", "Ministries", "The six ministries of LCC Nakuru: Eagles, Daughters of Faith, Youth Ablaze, Kingdom Kids, Evangelism, and Mission and Discipleship (EDM). Find where you belong.",
    ministries_page.render(C, SO), current="ministries.html")

YOUTH_LD = {"@context": "https://schema.org", "@type": "Event", "name": "Youth Ablaze", "description": "The Sunday service of the youth ministry at Life Celebration Centre, Nakuru.", "url": BASE + "youth-ablaze.html",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "organizer": {"@id": BASE + "#church"},
            "eventSchedule": {"@type": "Schedule", "repeatFrequency": "P1W", "byDay": "https://schema.org/Sunday", "startTime": "13:00:00", "endTime": "14:30:00", "scheduleTimezone": "Africa/Nairobi"},
            "location": {"@type": "Place", "name": "Life Celebration Centre (LCC), Nakuru", "address": {"@type": "PostalAddress", "streetAddress": CT["street"], "addressLocality": CT["city"], "addressCountry": CT["country"]}}}
for f, t, d, body in family_pages.pages(C):
    P[f] = page(f, t, d, body, current="ministries.html", extra_ld=[YOUTH_LD] if f == "youth-ablaze.html" else None)
for f, t, d, body in more_pages.pages(C):
    P[f] = page(f, t, d, body, current="community-outreach.html" if f.startswith("rehab") else f)

# Visual blueprint: Pinterest pin 703757879316108861 ("The Haven Church", Phenomenon Studio).
# See docs/design-references/haven-pin-placement.md and docs/lcc-design-transformation/.
first_sunday = [
    ("Arrive", "General Kariba Street, Freehold, Nakuru. Our ushers are happy to help when you arrive."),
    ("Find a seat", "Our ushers will help you find a seat. Come as you are: you'll see everything from Sunday best to casual wear."),
    ("Worship", "Expect heartfelt worship and prayer. Sing along, or simply listen. There's no pressure to stand up."),
    ("The Word", "A message from the Bible. Many of Rev. Elijah Mwangi's messages are on our YouTube channel if you'd like to listen first."),
    ("Stay a while", "Stay for Connection Time and meet the church family. Ask the welcome team about children's ministry, serving or prayer. There's no pressure to give; simply come and be with us."),
]
def visit_services():
    sv = C["services"]
    rows = "".join(f'<li><span class="hv-day">{e(i["day"])}</span><b>{e(i["name"])}</b><span class="hv-time">{e(i["time"])}{"" if sv["verified"] else " <em>(to be confirmed)</em>"}</span><span class="hv-detail">{e(i["detail"])}</span></li>' for i in sv["items"])
    note = f'<p class="hv-note">{e(sv.get("times_note") if sv["verified"] else sv.get("note"))}</p>'
    return f'<ul class="hv-services" data-cms="services-visit">{rows}</ul>{note}'

P["visit.html"] = page("visit.html", "Plan your visit", "Plan your first visit to Life Celebration Centre, General Kariba Street, Freehold, Nakuru: service times, directions and what to expect.",
studio_pages.visit(C, first_sunday, visit_services()), current="visit.html")

for f, (t, d, body) in prayer_page.pages(C).items():
    P[f] = page(f, t, d, body, current="testimonies.html")
P["testimonies.html"] = page("testimonies.html", "Prayers & Testimonies", "Prayer services at Life Celebration Centre (LCC) Nakuru: Monday mornings, Friday evenings and nights of prayer. Ask for prayer, read testimonies and share yours.",
    testimonies_page.page(C, S), current="testimonies.html")

SERMONS = MSGS
P["sermons.html"] = page("sermons.html", "Sermons & media", "Watch sermons by Rev. Elijah Mwangi, worship by One Accord Ministers and Cutting Edge Conference sessions from LCC Nakuru.",
    story_pages.sermons(C), current="sermons.html", extra_ld=[{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
    {"@type": "ListItem", "position": i + 1, "item": {"@type": "VideoObject", "name": v["full_title"], "thumbnailUrl": f"https://i.ytimg.com/vi/{v['id']}/hqdefault.jpg", "embedUrl": f"https://www.youtube-nocookie.com/embed/{v['id']}", "contentUrl": f"https://www.youtube.com/watch?v={v['id']}", "description": v["full_title"] + " — Life Celebration Centre, Nakuru", "uploadDate": "2026-01-01" if False else None}} for i, v in enumerate(C["videos"][:10])]}])

ev_ld = [{"@context": "https://schema.org", "@type": "Event", "name": ev["title"], "startDate": ev["start"], "endDate": ev["end"],
          "eventStatus": "https://schema.org/EventScheduled", "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
          "location": {"@type": "Place", "name": "Deliverance Church LCC", "address": {"@type": "PostalAddress", "streetAddress": "General Kariba Street, Freehold", "addressLocality": "Nakuru", "addressCountry": "KE"}},
          "organizer": {"@type": "Organization", "name": S["org"], "url": BASE}, "description": ev["summary"], "url": ev.get("external") or BASE + ev["url"]} for ev in [CONF_EV] + [x for x in UPCOMING if x is not CONF_EV]]


P["events.html"] = page("events.html", "Events", "Events at Life Celebration Centre (LCC) Nakuru: the Cutting Edge Conference 2027, an event calendar, the regular programme and an archive of past events since 2018.",
                        events_page.render(C, UPCOMING, CONF_EV, ev_slug)[0], current="events.html", extra_ld=ev_ld)

# ---- one page per past event (same addresses as v2.2, so existing links keep working)
for _ev in C["past_events"]:
    _v = next((v for v in C["videos"] if v["id"] == _ev.get("video")), None)
    _key = re.sub(r"[^a-z]", "", re.sub(r" (19|20)[0-9][0-9].*", "", _ev["title"]).lower())
    _yr = (re.findall(r"20[0-9][0-9]", _ev["title"]) or [""])[0]
    _rel = [v for v in C["videos"] if v is not _v and _key in re.sub(r"[^a-z]", "", v["title"].lower()) and (_yr in v["title"] or not re.search(r"20[0-9][0-9]", v["title"]))][:6]
    P[ev_slug(_ev)] = page(ev_slug(_ev), _ev["title"], f'{_ev["title"]} at Life Celebration Centre (LCC) Nakuru, {_ev["when"]}. {_ev["summary"]}',
f"""
<section class="ed-hero"><div class="wrap ed-in">
 <div><a class="ed-back" href="events.html">← All events</a>
 <span class="eyebrow">Past event · {e(_ev['category'])}</span><h1>{e(_ev['title'])}</h1><p class="lead">{e(_ev['summary'])}</p>
 <dl><div><dt>When</dt><dd>{e(_ev['when'])}</dd></div><div><dt>Where</dt><dd>LCC, Freehold, Nakuru</dd></div></dl></div>
 {video_card(_v, lazy=False) if _v else ''}
</div></section>
""" + (f"""<section class="sec"><div class="wrap"><div class="sec-head"><h2>More from this event</h2></div><div class="videos">{''.join(video_card(v) for v in _rel)}</div></div></section>""" if _rel else ""), current="events.html")

# ---- service times
_svc_note = C["services"].get("times_note", "") if C["services"]["verified"] else C["services"].get("note", "")
P["services.html"] = page("services.html", "Service times", f"Service times at LCC Nakuru: {SUN_TEXT}, every Sunday, with prayer and Bible study on Monday, Tuesday, Wednesday and Friday.",
f"""
<section class="sv-hero sv-photo" style="background-image:linear-gradient(90deg,rgba(14,11,9,.93) 0,rgba(14,11,9,.72) 55%,rgba(14,11,9,.62)),url(assets/img/scenes/hands-raised.webp)"><div class="wrap sv-in">
 <div><span class="eyebrow">Service times</span><h1>When we <em>gather.</em></h1><p class="lead">Three services every Sunday on General Kariba Street, Freehold. The First and Second Services stream live on YouTube, and there are special services and nights of prayer through the year.</p>
 <p class="btn-row"><a class="btn btn-sun" href="visit.html">Plan your visit</a><a class="btn btn-ghost-light" href="{watch_live.URL}">Watch live</a></p></div>
 <div class="sv-sun">{''.join(f'<div><small>{e(x["day"])} · {e(x["name"])}</small><b>{e(x["time"].split(" – ")[0])}</b><span>until {e(x["time"].split(" – ")[-1])}</span></div>' for x in SUNDAY)}</div>
</div></section>
{church_parts.week(C)}
<section class="sec"><div class="wrap"><div class="sec-head"><div><h2>Through the year</h2></div></div>
 <div class="yr-cards cards">{''.join(f'<div class="card"><span class="kind">{e(x["day"])}</span><h3>{e(x["name"])}</h3><p class="mt0"><b>{e(x["time"])}</b></p><p class="muted">{e(x["detail"])}</p>' + (f'<p><a href="{e(x["watch"])}" rel="noopener" target="_blank">Watch a recent one<span class="sr-only">: {e(x["name"])} (opens YouTube)</span></a></p>' if x.get("watch") else '') + '</div>' for x in C['services']['items'] if x not in SUNDAY)}</div>
 <p class="muted mt4">{e(_svc_note)}</p>
</div></section>
""", current="services.html")

# ---- watch live
P["watch.html"] = page("watch.html", "Watch live", "Join Life Celebration Centre (LCC) Nakuru online for worship, the Word and fellowship.", watch_live.section("h1", lazy=False), current="watch.html")

CONF_START = datetime.date.fromisoformat(CONF_EV["start"])
CONF_DAYS = []
for i in range(6):
    dd = CONF_START + datetime.timedelta(days=i)
    p = conf["programme"][0] if i == 0 else (conf["programme"][2] if i == 5 else conf["programme"][1])
    CONF_DAYS.append((dd, p))


P["conference.html"] = page("conference.html", "Cutting Edge Conference 2027", "Cutting Edge Conference 2027, 30 March – 4 April 2027 at LCC Nakuru. Theme: Commissioning for the Global Mission. Speakers, programme and official registration.",
    conference_page.render(C, CONF_START, "".join(video_card(v) for v in vids(conf["videos"]))), current="events.html", extra_ld=ev_ld[:1])

GAL_CATS = [("photo", "Church life"), ("worship", "Worship"), ("special", "Special services"), ("conference", "Conference"), ("sermon", "Messages")]
GAL_PHOTOS = [p for p in PHOTOS.values() if p["cat"] != "leadership"]
# curated frames from LCC's own videos (content.json -> library): real moments rather than repeated poster thumbnails
_FRAMES = {p["slug"]: p for p in C["library"] if p.get("yt")}
_FCAT = {"worship": "worship", "team": "worship", "conference": "conference", "events": "special", "youth": "special", "teaching": "sermon"}
GAL_VIDEOS = [{"key": k, "id": _FRAMES[k]["yt"], "frame": _FRAMES[k]["frame"], "title": _FRAMES[k]["short"], "alt": _FRAMES[k]["alt"],
               "category": "special" if k == "team-kesha" else _FCAT[_FRAMES[k]["cat"]]}
              for k in ("praise-oct-hand-raised", "cec26-final-day", "word-raised-hand", "intervarsity-student", "team-white-second-service",
                        "cec26-delegates-hands", "summit-session3", "praise-jul-joy", "cec26-preaching", "team-kesha", "worship-smile",
                        "cec26-team-maracas", "word-pulpit", "pastors-spouses", "team-rejesha-green")]
GALLERY = [x for pair in itertools.zip_longest(GAL_PHOTOS, GAL_VIDEOS) for x in pair if x]
P["news.html"] = page("news.html", "News & gallery", "News, stories and a gallery of moments from Life Celebration Centre (LCC) Nakuru.",
    news_page.render(C, photo_url, GALLERY, GAL_CATS, watch_live.URL), current=None)

P["give.html"] = page("give.html", "Give", "Give to Life Celebration Centre (LCC) Nakuru. Verified giving details are published after confirmation by the church office.",
    give_page.render(C), current="give.html")

CT_FAQ = [("What time are the services?", f"{SUN_TEXT}, every Sunday." if SUN_TEXT else f"Please call {CT['phone']}."),
          ("Is my prayer request private?", "Yes. Prayer requests are never published on this website and are seen only by the LCC pastoral team."),
          ("Where is the church?", f"{CT['street']}, {CT['city']}. Use “Get directions” at the top of this page."),
          ("Can I watch a service online?", "Yes. The First and Second Services stream live on our YouTube channel every week.")]
P["contact.html"] = page("contact.html", "Contact & prayer", "Contact Life Celebration Centre (LCC) Nakuru: phone 0722 864 864, General Kariba Street, Nakuru. Send a private prayer request.",
    contact_page.render(CT, SO, C["services"], CT_FAQ, SUN_TEXT or "Services"), current="contact.html")

for _slug, _title, _desc, _body in departments_page.pages(C):
    P[_slug] = page(_slug, _title, _desc, _body, current="departments.html")
for _slug, _title, _desc, _body in outreach_pages.pages(C):
    P[_slug] = page(_slug, _title, _desc, _body, current="home-churches.html" if _slug == "home-churches.html" else "community-outreach.html")
P["home-churches.html"] = page("home-churches.html", "Home Churches", homes_page.DESC, homes_page.body(C, prayer_page.when(C, "home-churches")), current="home-churches.html")
P["we-care.html"] = page("we-care.html", "We-Care Welfare Ministry", wecare_page.DESC, wecare_page.render(C), current="we-care.html")

# ---- Daily Devotion: written by private/devotions.php, which also serves it live (devotion.php). This copy is what rests in the folder.
def devotion_body():
    php = shutil.which("php") or "D:/xampp/php/php.exe"
    code = "require 'private/devotions.php'; $c = lcc_read_content(); $n = lcc_now(); $l = dv_live($n); echo dv_main($l, $l[0] ?? null, false, dv_ask([]), $n, $c['site']['url']);"
    return subprocess.run([php, "-r", "require 'private/bootstrap.php'; " + code], cwd=ROOT, check=True, capture_output=True).stdout.decode("utf-8")


DEVOTIONS = [d for d in json.loads((ROOT / "data/devotions.json").read_text(encoding="utf-8")) if d["date"] <= TODAY]
P["daily-devotion.html"] = page("daily-devotion.html", "Daily Devotion", "Begin your day with God. A Scripture, a short reflection and a prayer for every day from Life Celebration Centre (LCC) Nakuru.", devotion_body(), current=None)

P["privacy.html"] = page("privacy.html", "Privacy notice", "How the LCC Nakuru website handles your information, prayer requests, cookies and YouTube embeds.",
f"""
<div class="wrap"><header class="page-hero"><span class="eyebrow">Privacy</span><h1>Your privacy.</h1></header></div>
<section class="sec"><div class="wrap prose">
<h2>What we collect</h2><p>We collect only what you send through our contact, visit and prayer forms: your name (optional for prayer), how to reach you, and your message. Messages are stored privately on this website’s server and read by the church office. Prayer requests are never published and are read only by the LCC pastors or, if you choose so on the form, by the prayer team as well.</p>
<h2>Offering to serve, gifts for the Store, and home churches</h2><p>When you register for a department, offer to help with outreach, tell us about a gift, ask to join a home church, ask a question about a ministry, or ask for a call about the rehabilitation programme, we keep the details on that form: your name, phone number, email if you give it, the area you live in if you ask about a home church, and your answers. They are stored in a private part of this website’s server, read only by the church office and the team concerned, and never shown publicly. We ask nothing about health or money, so please leave those out. Ask us at any time and we will delete them.</p>
<h2>Your location</h2><p>The Home Churches map asks for your location only when you press “Find a Home Church Near Me”. Your device compares it with our zones and the website does not send or keep it.</p>
<h2>Cookies and embeds</h2><p>This site sets no tracking cookies. Videos use YouTube's privacy-enhanced mode (youtube-nocookie.com) and only load after you press play. When you play a video, YouTube's own privacy policy applies. Video thumbnails are loaded from YouTube's image servers.</p>
<h2>Photographs</h2><p>Photographs of church life are published with the church's approval. If you appear in one and would like it removed, please contact the church office.</p>
<h2>Fonts</h2><p>Fonts are served from this website, not from a third party.</p>
<h2>Your rights</h2><p>Under Kenya's Data Protection Act, 2019, you may ask to see or delete information you sent us. Contact <a href="mailto:{e(CT['email'])}">{e(CT['email'])}</a> or call {e(CT['phone'])}.</p>
<p class="muted">Last updated 2026-12-28.</p>
</div></section>
""")

P["404.html"] = page("404.html", "Page not found", "This page could not be found.",
"""<div class="wrap"><header class="page-hero"><span class="eyebrow">404</span><h1>This page has <em>wandered</em> off.</h1><p class="lead">Let's get you home.</p><p class="mt2"><a class="btn btn-solid" href="./">Go to the homepage</a></p></header></div>""")


def main():
    found_pages.css()
    about_page.css()
    give_page.css()
    # version the stylesheet and script so visitors get updates at once despite browser caching
    ver = {a: hashlib.sha256((ROOT / a).read_bytes()).hexdigest()[:8] for a in ("assets/css/fellowship.css", "assets/js/fellowship.js", "assets/css/mission.css", "assets/js/mission.js", "assets/css/devotion.css", "assets/js/devotion.js", "assets/css/homes.css", "assets/js/homes.js", "assets/css/sermons.css", "assets/js/sermons.js", "assets/css/stage.css", "assets/js/stage.js", "assets/css/colour.css", "assets/css/departments.css", "assets/js/departments.js", "assets/css/news.css", "assets/js/news.js", "assets/css/rites.css", "assets/css/momentum.css", "assets/js/rites.js", "assets/css/truth.css", "assets/js/truth.js", "assets/css/destiny.css", "assets/js/destiny.js", "assets/css/support.css", "assets/css/conference.css", "assets/css/pastor.css", "assets/css/upgrade.css", "assets/css/home.css", "assets/css/nav.css", "assets/js/nav.js", "assets/css/site.css", "assets/js/site.js", "assets/css/story.css", "assets/js/story.js", "assets/css/studio.css", "assets/js/studio.js", "assets/css/serve.css", "assets/js/serve.js", "assets/css/found.css", "assets/js/found.js", "assets/css/watch-live.css", "assets/css/about.css", "assets/js/about.js", "assets/css/give.css", "assets/js/give.js", "assets/css/recovery-gallery.css", "assets/js/recovery-gallery.js", "assets/css/read.css")}
    for name, src in P.items():
        src = re.sub(r'"uploadDate": null, ?', "", src)
        for a, v in ver.items():
            src = src.replace(f'"{a}"', f'"{a}?v={v}"')
        if name == "404.html":  # served for any missing address, so its links must not be relative
            src = re.sub(r'\b(href|src|data-pic)="(?!https?:|#|/|tel:|mailto:)(?:\./)?', lambda m: f'{m[1]}="{ROOT_PATH}', src)
        (ROOT / name).write_text(src, encoding="utf-8", newline="\n")
    urls = [n for n in P if n != "404.html"]
    sm = "".join(f"<url><loc>{BASE if u == 'index.html' else BASE + u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls + [f"devotion-{d['id']}.html" for d in DEVOTIONS])
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8", newline="\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\nDisallow: /private/\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8", newline="\n")
    # old v2.2 address: the gallery now lives on the News & gallery page
    (ROOT / "gallery.html").write_text(f'<!doctype html><html lang="en-KE"><head><meta charset="utf-8"><title>Gallery | {S["name"]}</title><meta name="robots" content="noindex"><link rel="canonical" href="{BASE}news.html"><meta http-equiv="refresh" content="0;url=news.html#gallery"></head><body><p><a href="news.html#gallery">Go to the gallery</a></p></body></html>\n', encoding="utf-8", newline="\n")
    (ROOT / "thursday-class.html").write_text(f'<!doctype html><html lang="en-KE"><head><meta charset="utf-8"><title>Rehabilitation programme | {S["name"]}</title><meta name="robots" content="noindex"><link rel="canonical" href="{BASE}rehabilitation-programme.html"><meta http-equiv="refresh" content="0;url=rehabilitation-programme.html"></head><body><p><a href="rehabilitation-programme.html">Go to the programme</a></p></body></html>\n', encoding="utf-8", newline="\n")
    print("built", len(P), "pages")


if __name__ == "__main__":
    main()
