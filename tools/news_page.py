"""News & gallery: a visual journal of church life. The heading opens on two pictures, one story leads, two follow, then the gallery and the playing strip.
Styles: assets/css/news.css. Behaviour: assets/js/news.js, and the picture and film viewer in assets/js/story.js.
The strip repeats the one on The Breez's gallery page (two rows drifting in opposite directions, 70 s and 80 s, same sizes and gaps),
with six silent loops made by tools/make_news_clips.py. All wording and facts come from data/content.json. Record: research/news-gallery-2."""
import datetime, html, re
from pathlib import Path

e = lambda s: html.escape(str(s or ""), quote=True)
ROOT = Path(__file__).resolve().parent.parent
IMG = "assets/img/"
CSS = '\n<link rel="stylesheet" href="assets/css/news.css">'
JS = '\n<script src="assets/js/news.js" defer></script>'
still = lambda vid, k: f"https://i.ytimg.com/vi/{e(vid)}/maxres{k}.jpg"
yt = lambda vid: f"https://www.youtube.com/watch?v={e(vid)}"
PLAY = '<svg class="st-tri" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.500v15l12.500-7.500z"/></svg>'
DOWN = '<svg viewBox="0 0 16 30" aria-hidden="true"><path d="M8 0v28M1 21l7 7 7-7"/></svg>'

# the order the 27 are hung in, and where a tile looks when it is cropped
ORDER = ("courtyard-greeting praise-express-worshipper baptism team-white-second-service cec26-final-day youth-group handshake-welcome word-raised-hand outreach-stage "
         "praise-jul-joy conquerors-entrance team-rejesha-green worship-gold fellowship-circle intervarsity-student courtyard-after-service worship-team-cross summit-session3 "
         "worship-smile cec26-delegates-hands pastors-spouses praise-oct-hand-raised team-kesha cec26-team-maracas cec26-preaching worship-open-hands word-pulpit").split()
FIRST = 12

# the strip: (photograph, words) or (loop, title, film id, date)
ROW1 = [("loop-journey/arms", "A woman lifts her arms in worship"), ("thanksgiving", "Thanksgiving Sunday 2026", "6i60nu_Ilbo"), ("serve/d-welcome", "Two women greet each other with a handshake"),
        ("come/choir", "Singers in white and pink"), ("youth", "Raise Your Game Youth Conference 2026", "J9mpD4ASpug"), ("serve/w-table", "Members share a meal around a table"),
        ("loop/serve-4", "A singer at the microphone"), ("women", "Daughters of Faith Conference 2024", "7oLiVxHMQlI"), ("six/kids-stage", "Kingdom Kids sing with their leader on stage")]
ROW2 = [("serve/d-robes", "The choir in blue robes on the LCC stage"), ("praise", "Praise Express, October 2026", "I-Zw0aavDF4"), ("serve/d-embrace", "Two men embrace outside the church"),
        ("six/evan-football", "Two football teams meet before a match"), ("outreach", "Outreach before the Echariria mission, December 2021", "GaGFV-hvLTo"), ("serve/d-serve", "Women serve food together"),
        ("loop-journey/friends", "Two friends talk after the service"), ("conference", "Cutting Edge Conference 2026", "GOjZxrPfljE"), ("serve/w-one", "The congregation stands together in worship")]


def when(d):
    return datetime.datetime.strptime(d, "%Y-%m").strftime("%B %Y") if len(d) == 7 else d


def sizes(stem):
    return sorted((int(re.search(r"-(\d+)\.webp$", p.name)[1]), p.name) for p in (ROOT / IMG / stem).parent.glob(stem.split("/")[1] + "-*.webp") if re.fullmatch(re.escape(stem.split("/")[1]) + r"-\d+\.webp", p.name))


def grove():
    """55 seedlings on one line, one for every year"""
    o = ""
    for i in range(55):
        h = 46 + (i * 37 % 23)
        x = 12 + i * 24
        o += f'<g style="--i:{i}"{" class=last" if i == 54 else ""}><path d="M{x} 80V{80 - h}"/><path d="M{x} {80 - h * .42:.0f}q-9-2-9-11q9 1 9 11ZM{x} {80 - h * .62:.0f}q8-2 8-10q-8 1-8 10ZM{x} {80 - h * .82:.0f}q-7-1-7-9q7 1 7 9ZM{x} {80 - h:.0f}q5-5 0-12q-5 7 0 12Z"/></g>'
    return f'<svg class="jr-grove" data-in="grow" viewBox="0 0 1320 84" role="img" aria-label="A line of 55 seedlings, one for every year"><path class="g" d="M0 81H1320"/>{o}</svg>'


def tile(t):
    if len(t) == 3:
        n, title, vid = t
        return (f'<a class="ps-t is-clip" data-k="{n}" data-film="{vid}" data-title="{e(title)}" href="{yt(vid)}" rel="noopener" target="_blank"><img src="{IMG}news/{n}-poster.webp" alt="{e(title)}: play the film" width="500" height="400" loading="lazy" decoding="async">'
                f'<video muted autoplay loop playsinline disablepictureinpicture preload="none" tabindex="-1" aria-hidden="true" data-src="{IMG}news/{n}.mp4"></video><i>{PLAY}</i></a>')
    s, alt = t
    z = sizes(s)
    sm, lg = next((x for x in z if x[0] >= 640), z[-1]), z[-1]
    folder = IMG + s.split("/")[0] + "/"
    return (f'<a class="ps-t" data-k="{s.split("/")[1]}" data-photo data-title="{e(alt)}" href="{folder}{lg[1]}"><img src="{folder}{sm[1]}" alt="{e(alt)}" width="640" height="512" loading="lazy" decoding="async"></a>')


def render(C, photo_url, gallery, cats, live):
    N = {n["slug"]: n for n in C["news"]}
    main = ("55-trees", "rejesha-live", "cutting-edge-2027-announced")
    lead, rej, conf = (N[k] for k in main)
    cf, extra = C["conference"], [n for n in C["news"] if n["slug"] not in main]
    total = len(gallery)
    film = lambda n, cls, inner: f'<a class="{cls}" href="{yt(n["video"])}" data-film="{e(n["video"])}" data-title="{e(n["title"])}" rel="noopener" target="_blank">{inner}</a>'

    hero = f"""<section class="st jr jr-hero" aria-labelledby="jr-h"><p class="jr-k">News &amp; gallery</p>
 <h1 id="jr-h"><span class="jr-l1">Stories of <img src="{IMG}events/thanksgiving-worship-900.webp" alt="" width="900" height="600" fetchpriority="high" decoding="async"></span> <span class="jr-l2"><img src="{IMG}come/embrace-640.webp" alt="" width="640" height="640" decoding="async"> <em>life</em> together.</span></h1>
 <div class="jr-foot"><p>News, moments and memories from Life Celebration Centre, gathered from our church life and our YouTube channel.</p>
  <nav aria-label="On this page"><a href="#latest">Latest news<span class="sr-only">, {len(C["news"])} stories</span><sup aria-hidden="true">{len(C["news"])}</sup>{DOWN}</a><a href="#gallery">Gallery<span class="sr-only">, {total} pictures and films</span><sup aria-hidden="true">{total}</sup>{DOWN}</a></nav></div></section>"""

    feat = f"""<section class="st jr jr-lead" id="55-trees" aria-labelledby="jr-f"><div class="jr-lead-p" data-in="clip">{film(lead, "st-film", f'<img src="{still(lead["video"], 3)}" alt="Tree seedlings are handed over at the 55 Trees for 55 Years planting" width="1280" height="720" decoding="async"><span class="st-play">{PLAY}</span><span class="sr-only">Play video: {e(lead["title"])}</span>')}</div>
 <div class="jr-lead-t"><p class="jr-date">Featured, {e(when(lead["date"]))}</p><h2 id="jr-f"><b>55</b> Trees for <b>55</b> Years</h2><p>{e(lead["summary"])}</p></div>{grove()}</section>"""

    lis = "".join(f'<li><a href="#{e(n["slug"])}"><time>{e(when(n["date"]))}</time><b>{e(n["title"])}</b></a></li>' for n in C["news"])
    song = f"""<article class="jr-song" id="rejesha-live" aria-labelledby="jr-r"><div class="jr-song-a" data-in="clip">{film(rej, "st-film", f'<img src="{still(rej["video"], 1)}" alt="Singers in green lead “Rejesha” from the LCC stage" width="1280" height="720" loading="lazy" decoding="async"><span class="st-play">{PLAY}</span><span class="sr-only">Play video: {e(rej["title"])}</span>')}</div>
  <h3 id="jr-r">“Rejesha”</h3><div class="jr-song-t"><p class="jr-by">Njoki Munyi live at LCC</p><p>{e(rej["summary"])}</p><p class="jr-date">{e(when(rej["date"]))}</p></div>
  <img class="jr-song-b" data-in="clip" src="{still(rej["video"], 2)}" alt="A singer lifts her voice during the performance" width="1280" height="720" loading="lazy" decoding="async"></article>"""
    event = f"""<article class="jr-conf" id="cutting-edge-2027-announced" aria-labelledby="jr-c"><img src="{IMG}events/conference-hall-900.webp" srcset="{IMG}events/conference-hall-900.webp 900w, {IMG}events/conference-hall-1536.webp 1536w" sizes="(max-width:760px) 100vw, 40vw" alt="Delegates fill the hall at a Cutting Edge Conference" width="1536" height="1024" loading="lazy" decoding="async" data-in="clip">
  <div><p class="jr-date">Coming event</p><h3 id="jr-c">Cutting Edge Conference 2027</h3><p class="jr-days"><span><b>30</b> March</span><i aria-hidden="true"></i><span class="sr-only">to</span><span><b>4</b> April</span></p>
  <p class="jr-theme">“{e(cf["theme"])}”</p><p class="jr-acts"><a class="btn btn-sun" href="{e(cf.get("site") or "https://cuttingedgeconference.co.ke/")}" rel="noopener" target="_blank">Conference website</a><a class="btn btn-ghost-light" href="{e(conf["link"])}">About the conference</a></p></div></article>"""
    more = "".join(f'<article class="jr-extra" id="{e(n["slug"])}"><p class="jr-date">{e(when(n["date"]))}</p><h3>{e(n["title"])}</h3><p>{e(n["summary"])}</p>' + (f'<p><a class="btn" href="{e(n["link"])}">Read more</a></p>' if n.get("link") else "") + (f'<p>{film(n, "btn", "Watch the video")}</p>' if n.get("video") else "") + "</article>" for n in extra)
    latest = f"""<section class="st jr jr-latest" id="latest" aria-labelledby="jr-n"><div class="jr-toc"><h2 id="jr-n">The latest news</h2><ol>{lis}</ol></div><div class="jr-pair">{song}{event}</div>{more}</section>"""

    rank = {k: i for i, k in enumerate(ORDER)}
    items, count = "", {}
    for n, v in enumerate(sorted(gallery, key=lambda v: rank.get(v.get("slug") or v.get("key"), 99))):
        alb = "photo" if v.get("slug") else v["category"]
        count[alb] = count.get(alb, 0) + 1
        out = " data-late" if n >= FIRST else ""
        if v.get("slug"):
            t = v["short"].replace(" · ", ", ")
            items += (f'<a class="jr-i" data-album="photo"{out} data-photo data-title="{e(t)}" data-note="{e(v["alt"])}" href="{photo_url(v["slug"], 1920)}"><img src="{photo_url(v["slug"], 1280)}" srcset="{photo_url(v["slug"], 640)} 640w, {photo_url(v["slug"], 1280)} 1280w" '
                      f'sizes="(max-width:760px) 60vw, 34vw" alt="{e(v["alt"])}" loading="lazy" decoding="async"><span>{e(t)}</span></a>')
        else:
            t = v["title"].replace(" · ", ", ")
            items += (f'<a class="jr-i is-film" data-album="{e(alb)}"{out} data-film="{e(v["id"])}" data-title="{e(t)}" data-note="{e(v["alt"])}" href="{yt(v["id"])}" rel="noopener" target="_blank"><img src="{still(v["id"], v["frame"])}" alt="{e(v["alt"])}" width="1280" height="720" loading="lazy" decoding="async">'
                      f'<i>{PLAY}</i><span>{e(t)}</span><span class="sr-only"> (play video)</span></a>')
    btn = lambda k, n, c, on: f'<button type="button" data-album-btn="{k}" aria-pressed="{on}">{n}<sup>{c}</sup></button>'
    tabs = btn("all", "All albums", total, "true") + "".join(btn(k, n, count[k], "false") for k, n in cats if count.get(k))
    gal = f"""<section class="st jr jr-gal" id="gallery" aria-labelledby="jr-g"><div class="jr-gal-h"><h2 id="jr-g"><small>Gallery</small> <span data-album-name aria-live="polite">All albums</span></h2><div class="jr-tabs" role="group" aria-label="Choose an album">{tabs}</div></div>
 <div class="jr-wall" data-jr data-set>{items}</div>
 <p class="jr-more" hidden><button type="button" class="btn">Show all {total}</button></p></section>"""

    row = lambda c, r: f'<div class="ps-row ps-row--{c}"><div class="ps-track">{"".join(map(tile, r))}</div></div>'
    strip = f"""<section class="st jr ps" aria-labelledby="ps-h" data-ps><h2 id="ps-h" class="sr-only">Church life in motion</h2>
 <div class="ps-rows" data-set>{row("l", ROW1)}{row("r", ROW2)}</div>
 <div class="ps-foot"><p>Photographs by the LCC media team, published with the church’s approval. Other images are frames from our YouTube videos; select one to play it. If you appear in a photograph and would like it removed, please <a href="contact.html">contact the church office</a>.</p>
 <button type="button" data-ps-stop hidden aria-pressed="false"><i aria-hidden="true"></i><span>Pause</span></button></div></section>"""

    sun = [s for s in C["services"]["items"] if s["day"] == "Sunday"]
    times = "".join(f'<div><dt>{e(s["name"].replace("Sunday ", ""))}</dt><dd>{e(s["time"])}</dd></div>' for s in sun)
    end = f"""<section class="st jr jr-end" aria-labelledby="jr-e"><figure data-in="clip"><img src="{photo_url("courtyard-after-service", 1280)}" srcset="{photo_url("courtyard-after-service", 640)} 640w, {photo_url("courtyard-after-service", 1280)} 1280w" sizes="(max-width:760px) 100vw, 52vw" alt="Members gather in the courtyard after a Sunday service" width="1280" height="853" loading="lazy" decoding="async"></figure>
 <div><p class="jr-k">Come as you are.</p><h2 id="jr-e">Let’s meet <em>in person.</em></h2><p>Sundays at LCC</p><dl>{times}</dl><p class="jr-acts"><a class="btn btn-solid" href="visit.html">Plan your visit</a><a class="btn" href="{live}">Watch live</a></p></div></section>"""
    return hero + feat + latest + gal + strip + end
