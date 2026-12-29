"""Church family (about.html), News & gallery, Sermons and Give. Styles: assets/css/story.css, behaviour: assets/js/story.js.
Records: research/church-family, research/news-gallery, research/watch-listen-grow, design-research/give-page.
All wording and facts come from data/content.json; nothing here is invented."""
import datetime, html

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
def sermons(C, msgs, video_card, sun_text):
    yt_url = e(C["social"]["youtube"])
    L, rest = msgs[0], msgs[1:6]
    n = {}
    for v in C["videos"]:
        n[v["category"]] = n.get(v["category"], 0) + 1
    hero = f"""<section class="st wl-hero"><span class="eyebrow">Sermons &amp; media</span>
 <h1><span class="l1">Watch, <i style="background-image:url({IMG}events/sanctuary-stage-1400.webp)"></i></span><span class="l2"><i style="background-image:url({IMG}loop-journey/crowd-1600.webp)"></i> listen</span><span class="l3">and <em>grow.</em> <i style="background-image:url({IMG}loop-journey/notes-1300.webp)"></i></span></h1>
 <div class="wl-hero-b"><p>Messages, worship and conference sessions from our YouTube channel. Videos load only when you press play, which saves your data.</p>
 <p class="wl-acts"><a class="btn btn-sun" href="https://live.lcc.germaineinstitute.ac.ke/">Watch a service</a><a class="btn btn-ghost-light" href="#library">Browse the library</a></p></div></section>"""
    latest = f"""<section class="st wl-new" aria-labelledby="wl-n"><div class="wl-new-f" data-in="clip">{film(L["id"], L["title"], "st-film", f'<img src="{still(L["id"], 2)}" alt="" width="1280" height="720" loading="lazy" decoding="async"><span class="st-play">{PLAY}</span><span class="sr-only">Play video: {e(L["title"])}</span>')}</div>
 <div class="wl-new-t"><div><span class="eyebrow">Latest message, {e(L["published"])}</span><h2 id="wl-n">Listen, watch, <em>believe.</em></h2></div><div><p class="wl-title">{e(L["title"])}</p>{f"<p>{e(L['speaker'])}</p>" if L.get("speaker") else ""}<p><a class="btn btn-ghost-light" href="{yt_url}" rel="noopener" target="_blank">More on YouTube</a></p></div></div></section>"""
    COLS = [("sermon", "Messages", "Preaching and teaching", "vOY1KQTa7A0", 2), ("service", "Sunday services", "First and Second Service", "iHh3K3p36Y8", 2), ("worship", "Worship", "One Accord Ministers and guests", "20Fv5KWwnww", 2), ("conference", "Conference", "Cutting Edge sessions", "5uGdOfLn0gw", 2)]
    cols = f"""<section class="st wl-cols" aria-labelledby="wl-c" data-cols><h2 id="wl-c">Featured collections</h2><ul>{"".join(f'<li><a href="#library" data-pick="{k}"{" class=on" if not i else ""}><img src="{still(v, f)}" alt="" width="1280" height="720" loading="lazy" decoding="async"><b>{e(t)}</b><span>{n.get(k, 0)} videos</span><small>{e(s)}</small></a></li>' for i, (k, t, s, v, f) in enumerate(COLS))}</ul>
 <div class="wl-pics" aria-hidden="true">{"".join(f'<img class="{"" if i else "on"}" src="{still(v, f)}" alt="" width="1280" height="720" loading="lazy" decoding="async">' for i, (k, t, s, v, f) in enumerate(COLS))}</div></section>"""
    FR = {"G42rnliv3qs": 2, "sz27eu5Ikhs": 1, "6i60nu_Ilbo": 3, "VGk3LhuTbck": 2, "iHh3K3p36Y8": 2, "ObF54lSqEnA": 2, "ajtVtIPGHdQ": 3, "gZ1vW5RiIjw": 3, "adrrFrOKE90": 3, "xYOvwzOSPeE": 3}
    recent = f"""<section class="st wl-rec" aria-labelledby="wl-r"><div class="wl-rec-h"><h2 id="wl-r">More to watch</h2><p>Recent messages</p></div><ol>{"".join(f'<li>{film(v["id"], v["title"], "", f"""<span class="wl-shot"><img src="{still(v["id"], FR.get(v["id"], "default"))}" alt="" width="1280" height="720" loading="lazy" decoding="async"><i>{PLAY}</i></span><b>{e(v["title"])}</b><small>{e(" · ".join(x for x in ("" if v.get("speaker") and v["speaker"] in v["title"] else v.get("speaker"), v["published"]) if x))}</small><span class="sr-only"> (play video)</span>""")}</li>' for v in rest)}</ol></section>"""
    F = [("all", "All", len(C["videos"]))] + [(k, t, n.get(k, 0)) for k, t in (("sermon", "Messages"), ("service", "Sunday services"), ("praise", "Praise Express"), ("special", "Special services"), ("worship", "Worship"), ("conference", "Conference"), ("story", "Stories"))]
    lib = f"""<section class="st wl-lib" id="library-top" aria-labelledby="wl-l"><div class="wl-lib-h"><h2 id="wl-l">Every video</h2><div><label for="q">Search by title or speaker</label><input class="wl-q" id="q" type="search" autocomplete="off"></div></div>
 <div class="wl-tabs" role="group" aria-label="Filter videos">{"".join(f'<button class="chip" type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}<sup>{c}</sup></button>' for k, t, c in F)}</div>
 <p class="wl-count" aria-live="polite" id="count"></p>
 <div class="videos" id="library" data-cms="videos">{"".join(video_card(v) for v in C["videos"])}</div>
 <p class="empty" id="empty" hidden>No videos match that search. Try another word, or choose All.</p>
 <p class="wl-more"><button class="btn btn-ghost-light" type="button" id="more" hidden>Show all videos</button><a class="wl-yt" href="{yt_url}" rel="noopener" target="_blank">See everything on YouTube</a></p></section>"""
    close = f"""<section class="st wl-end" aria-labelledby="wl-e"><img src="{IMG}loop-journey/friends-1200.webp" alt="Two church members share a smile after a service" width="1200" height="944" loading="lazy" decoding="async" data-in="clip">
 <div><span class="eyebrow">Come as you are</span><h2 id="wl-e">Let's meet <em>in person.</em></h2><p>Sundays at LCC: {e(sun_text)}.</p><p class="wl-acts"><a class="btn btn-sun" href="visit.html">Plan your visit</a><a class="btn btn-ghost-light" href="https://live.lcc.germaineinstitute.ac.ke/">Watch live</a></p></div></section>"""
    return hero + latest + cols + recent + lib + close


# ------------------------------------------------------------------ Give
