"""Church family (about.html), News & gallery, Sermons and Give. Styles: assets/css/story.css, behaviour: assets/js/story.js.
Records: research/church-family, research/news-gallery, research/watch-listen-grow, design-research/give-page.
All wording and facts come from data/content.json; nothing here is invented."""
import datetime, html
import sermon_page

e = lambda s: html.escape(str(s or ""), quote=True)
IMG = "assets/img/"
still = lambda vid, k="default": f"https://i.ytimg.com/vi/{e(vid)}/maxres{k}.jpg"
yt = lambda vid: f"https://www.youtube.com/watch?v={e(vid)}"
PLAY = '<svg class="st-tri" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12.500-7.500z"/></svg>'
PREV = '<svg viewBox="0 0 44 16" aria-hidden="true"><path d="M44 8H2M9 1L2 8l7 7"/></svg>'
NEXT = '<svg viewBox="0 0 44 16" aria-hidden="true"><path d="M0 8h42M35 1l7 7-7 7"/></svg>'


def film(vid, title, cls="", inner=""):
    """A link that opens the film in the page's player. Without script it opens YouTube."""
    return f'<a class="{cls}" href="{yt(vid)}" data-film="{e(vid)}" data-title="{e(title)}" rel="noopener" target="_blank">{inner}</a>'


# ------------------------------------------------------------------ Church family
MOMENTS = [("fellowship-circle", "Togetherness", .42), ("baptism", "New beginnings", .53), ("courtyard-greeting", "Moments of connection", .57), ("courtyard-after-service", "Life together", .55)]


def family(text, photo_url, photo_alt):
    figs = "".join(
        f'<figure class="fw-i{"" if i else " on"}" style="--f:{f}"><button type="button" aria-pressed="{"false" if i else "true"}" aria-label="Show {e(n)}"><img src="{photo_url(s, 1280)}" srcset="{photo_url(s, 640)} 640w, {photo_url(s, 1280)} 1280w" sizes="(max-width:760px) 165vw, 72vw" alt="{e(photo_alt(s))}" width="1280" height="853" loading="lazy" decoding="async"></button>'
        f'<figcaption><b>{e(n)}</b><span>{e(photo_alt(s))}.</span></figcaption></figure>' for i, (s, n, f) in enumerate(MOMENTS))
    return f"""<section class="st fw" aria-labelledby="fam-h" data-fw>
 <div class="fw-top"><div><span class="eyebrow">Church family</span><h2 id="fam-h">Life beyond Sunday</h2></div>
  <div><p>{e(text)}</p><a class="btn" href="news.html#gallery">See the gallery</a></div></div>
 <div class="fw-wall" role="group" aria-label="Four moments in the life of the church">{figs}</div>
 <div class="fw-nav"><button type="button" data-fw-go="-1" aria-label="Previous moment">{PREV}</button><span aria-live="polite"><b data-fw-n>1</b> / 4</span><button type="button" data-fw-go="1" aria-label="Next moment">{NEXT}</button></div>
</section>"""


# ------------------------------------------------------------------ News & gallery
def when(d):
    return f"{datetime.date.fromisoformat(d + '-01'):%B %Y}" if len(d) == 7 else d


def news(C, photo_url, gallery, cats):
    N = {n["slug"]: n for n in C["news"]}
    lead, rej, conf = (N.get(k) for k in ("55-trees", "rejesha-live", "cutting-edge-2027-announced"))
    cf, extra = C["conference"], [n for n in C["news"] if n["slug"] not in ("55-trees", "rejesha-live", "cutting-edge-2027-announced")]
    line = [("loop-journey/sisters", 600, 1.52, "a"), ("events/thanksgiving-worship", 900, 1.5, "b"), ("come/embrace", 640, 1, "c"), ("loop-journey/circle", 700, 1.61, "d"), ("events/praise-express-a", 900, 1.5, "e")]
    hero = f"""<section class="st nj-hero"><div class="nj-say"><span class="eyebrow">News &amp; gallery</span><h1><span>Stories of <em>life</em></span> <span>together.</span></h1>
  <div><p><span class="nj-first">News, moments and memories</span> from Life Celebration Centre, gathered from our church life and our YouTube channel.</p>
  <p class="nj-jump"><a class="btn btn-solid" href="#latest">Latest news</a><a class="btn" href="#gallery">Gallery</a></p></div></div>
 <div class="nj-line" aria-hidden="true">{"".join(f'<img class="{c}" src="{IMG}{s}-{w}.webp" alt="" width="{int(400 * r)}" height="400" decoding="async">' for s, w, r, c in line)}</div></section>"""
    feat = f"""<section class="st nj-lead" id="55-trees" aria-labelledby="nj-l"><div class="nj-lead-p" data-in="clip">{film(lead["video"], lead["title"], "st-film", f'<img src="{still(lead["video"], 3)}" alt="Tree seedlings are handed over at the 55 Trees for 55 Years planting" width="1280" height="720" decoding="async"><span class="st-play">{PLAY}</span><span class="sr-only">Play video: {e(lead["title"])}</span>')}</div>
  <div class="nj-lead-t"><p class="nj-date">Featured, {e(when(lead["date"]))}</p><h2 id="nj-l"><b>55</b> Trees <span>for</span> <b>55</b> Years</h2><p>{e(lead["summary"])}</p></div></section>""" if lead else ""
    lis = "".join(f'<li><a href="#{e(n["slug"])}"><span>{i}</span><b>{e(n["title"])}</b><time>{e(when(n["date"]))}</time></a></li>' for i, n in enumerate(C["news"], 1))
    latest = f"""<section class="st nj-list" id="latest" aria-labelledby="nj-h"><h2 id="nj-h">The latest news</h2><ol>{lis}</ol></section>"""
    song = f"""<section class="st nj-song" id="rejesha-live" aria-labelledby="nj-s"><h2 id="nj-s">“Rejesha”<span>Njoki Munyi live at LCC</span></h2>
  <div class="nj-song-a" data-in="clip">{film(rej["video"], rej["title"], "st-film", f'<img src="{still(rej["video"], 1)}" alt="Singers in green lead “Rejesha” from the LCC stage" width="1280" height="720" loading="lazy" decoding="async"><span class="st-play">{PLAY}</span><span class="sr-only">Play video: {e(rej["title"])}</span>')}</div>
  <img class="nj-song-b" data-in="clip" src="{still(rej["video"], 2)}" alt="A singer lifts her voice during the performance" width="1280" height="720" loading="lazy" decoding="async">
  <div class="nj-song-t"><p class="nj-date">{e(when(rej["date"]))}</p><p>{e(rej["summary"])}</p></div></section>""" if rej else ""
    conference = f"""<section class="st nj-conf" id="cutting-edge-2027-announced" aria-labelledby="nj-c"><img src="{IMG}events/conference-hall-1536.webp" srcset="{IMG}events/conference-hall-900.webp 900w, {IMG}events/conference-hall-1536.webp 1536w" sizes="(max-width:760px) 100vw, 46vw" alt="Delegates fill the hall at a Cutting Edge Conference" width="1536" height="1024" loading="lazy" decoding="async" data-in="clip">
  <div><h2 id="nj-c">Cutting Edge Conference 2027</h2><p class="nj-days"><b>30</b><i>March to</i><b>4</b><i>April</i></p>
  <p class="nj-theme">“{e(cf["theme"])}”</p><p class="nj-acts"><a class="btn btn-sun" href="{e(cf.get("site") or "https://cuttingedgeconference.co.ke/")}" rel="noopener" target="_blank">Conference website</a><a class="btn btn-ghost-light" href="{e(conf["link"])}">About the conference</a></p></div></section>""" if conf else ""
    more = "".join(f'<section class="st nj-extra" id="{e(n["slug"])}"><p class="nj-date">{e(when(n["date"]))}</p><h2>{e(n["title"])}</h2><p>{e(n["summary"])}</p>' + (f'<p><a class="btn" href="{e(n["link"])}">Read more</a></p>' if n.get("link") else "") + (f'<p>{film(n["video"], n["title"], "btn", "Watch the video")}</p>' if n.get("video") else "") + "</section>" for n in extra)
    items, count = "", {}
    for v in gallery:
        alb = "photo" if v.get("slug") else v["category"]
        count[alb] = count.get(alb, 0) + 1
        if v.get("slug"):
            r = {"worship-team-cross": 1.6, "youth-group": 1.6}.get(v["slug"], .8 if v["cat"] == "worship" else 1.5)
            items += f'<a class="ng-i" style="--r:{r}" data-album="photo" data-photo href="{photo_url(v["slug"], 1920)}"><img src="{photo_url(v["slug"], 1280)}" srcset="{photo_url(v["slug"], 640)} 640w, {photo_url(v["slug"], 1280)} 1280w" sizes="(max-width:760px) 92vw, 45vw" alt="{e(v["alt"])}" loading="lazy" decoding="async"><span>{e(v["short"].replace(" · ", ", "))}</span></a>'
        else:
            items += f'<a class="ng-i is-film" style="--r:1.778" data-album="{e(alb)}" data-film="{e(v["id"])}" data-title="{e(v["title"])}" href="{yt(v["id"])}" rel="noopener" target="_blank"><img src="{still(v["id"], v["frame"])}" alt="{e(v["alt"])}" loading="lazy" decoding="async"><i>{PLAY}</i><span>{e(v["title"].replace(" · ", ", "))}</span><span class="sr-only"> (play video)</span></a>'
    btn = lambda k, n, c, on: f'<button type="button" data-album-btn="{k}" aria-pressed="{on}">{n}<sup>{c}</sup></button>'
    tabs = btn("all", "All albums", sum(count.values()), "true") + "".join(btn(k, n, count[k], "false") for k, n in cats if count.get(k))
    gal = f"""<section class="st ng" id="gallery" aria-labelledby="ng-h"><div class="ng-head"><h2 id="ng-h"><small>You're now browsing</small> <span data-album-name aria-live="polite">all albums</span></h2>
  <div class="ng-tabs" role="group" aria-label="Choose an album">{tabs}</div></div>
 <div class="ng-wall" data-ng>{items}</div>
 <p class="ng-note">Photographs by the LCC media team, published with the church’s approval. Other images are frames from our YouTube videos; select one to play it. If you appear in a photograph and would like it removed, please <a href="contact.html">contact the church office</a>.</p></section>"""
    return hero + feat + latest + song + conference + more + gal


# ------------------------------------------------------------------ Sermons
def sermons(C):
    hero = f"""<section class="st wl-hero"><span class="eyebrow">Sermons &amp; media</span>
 <h1><span class="l1">Watch, <i style="background-image:url({IMG}events/sanctuary-stage-1400.webp)"></i></span><span class="l2"><i style="background-image:url({IMG}loop-journey/crowd-1600.webp)"></i> listen</span><span class="l3">and <em>grow.</em> <i style="background-image:url({IMG}loop-journey/notes-1300.webp)"></i></span></h1>
 <div class="wl-hero-b"><p>Messages, worship and conference sessions from our YouTube channel. Videos load only when you press play, which saves your data.</p>
 <p class="wl-acts"><a class="btn btn-sun" href="https://live.lcc.germaineinstitute.ac.ke/">Watch a service</a><a class="btn btn-ghost-light" href="#library">Browse the library</a></p></div></section>"""
    return hero + sermon_page.below(C)


# ------------------------------------------------------------------ Give
