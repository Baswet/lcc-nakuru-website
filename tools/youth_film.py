"""The Youth Ablaze film: one real LCC service on YouTube, shown on the homepage and on the Youth Ablaze page.

Facts come from YouTube itself (title, minister, channel, stream time 13 April 2025, length 3:10:55). YouTube does not
label the stream "Youth Ablaze", so the words here call it what it is: a Sunday service at LCC. Sources and the
two chapter times are recorded in research/youth-film/RECORD.md.
"""
import html

e = lambda s: html.escape(str(s), quote=True)
D = "assets/img/youth/"
FILM = {"id": "57lLVSkucRU", "title": "Honor a Foundation for Destiny Fulfillment", "by": "Minister Valentino", "date": "13 April 2025", "iso": "2025-04-13", "length": 11455,
        "cues": [(100, "Worship", "1:40"), (4100, "The message", "1:08:20")]}
MORE = [("fgq2wgHKiW8", "intervarsity", "InterVarsity Worship Experience", "Season 2", "24 October 2025"),
        ("wWnYr5hWEsc", "youth-choir", "Days of Elijah", "LCC Youth Choir", "6 March 2022"),
        ("MpPaL6IxxPI", "youth-service", "Welcome to Youth Service", "Worship and welcome", "19 September 2021")]
TRI = '<svg viewBox="0 0 100 100" aria-hidden="true"><path class="p1" d="M6 4L96 50 6 96z"/><path class="p2" d="M36 33L68 50 36 67z"/></svg>'


def pic(n, alt, sizes, w=1280, lazy=True):
    return f'<img src="{D}{n}-1280.webp" srcset="{D}{n}-640.webp 640w, {D}{n}-1280.webp 1280w" sizes="{sizes}" width="1280" height="720" alt="{e(alt)}"{" loading=lazy" if lazy else ""} decoding="async">'


def play(vid, name, start=0):
    return f'<button class="play yf-p" type="button" data-yt="{vid}"{f" data-start={start}" if start else ""} aria-label="Play video: {e(name)}">{TRI}</button>'


def cues():
    """The whole service as one line, with the two places people look for."""
    F = FILM
    b = "".join(f'<button type="button" data-cue="{s}" style="--t:{s / F["length"]:.4f}"><b>{n}</b><span>{t}</span></button>' for s, n, t in F["cues"])
    return f'<div class="yf-line" role="group" aria-label="Start the film at">{b}<i aria-hidden="true"></i></div>'


def film(home=False):
    F = FILM
    still = pic("film-praise", "Praise leaders in checked shirts sing and dance under pink light at LCC", "(max-width:760px) 100vw, 76vw") if home else pic("film-choir", "Young singers in checked shirts dance together on the steps at LCC", "100vw")
    head = '<h2 id="yf"><span>Youth</span> <span>Ablaze</span></h2>' if home else '<h2 id="yf"><span>Watch.</span> <span>Then come.</span></h2>'
    words = f'<p class="yf-w"><strong>{e(F["title"])}</strong><span>{e(F["by"])}. A Sunday service at Life Celebration Centre, <time datetime="{F["iso"]}">{F["date"]}</time>.</span></p>'
    more = ('<img class="yf-ring" src="assets/img/six/youth-ring-800.webp" width="800" height="533" alt="Young people from LCC join hands in a great ring on the grass" loading="lazy" decoding="async">'
            '<p class="yf-go"><a href="youth-ablaze.html">Explore Youth Ablaze <span aria-hidden="true">→</span></a></p>') if home else ""
    return (f'<section class="yf {"yf-home" if home else "yf-page"}" id="film" aria-labelledby="yf">{head}'
            f'<div class="yf-f frame">{still}{play(F["id"], F["title"] + ", " + F["by"], F["cues"][0][0])}</div>'
            f'<div class="yf-b">{words}{cues()}{more}</div>'
            f'<noscript><p class="yf-w"><a href="https://www.youtube.com/watch?v={F["id"]}">Watch on YouTube</a></p></noscript></section>')


def life(img):
    """Life at Youth Ablaze: the two photographs already on the page, joined by a short silent film from the Youth Chapel."""
    a = img("g-deck", "A young man at a music deck throws his arms wide and smiles", "(max-width:760px) 92vw, 60vw", pos="60% 30%")
    b = img("g-team", "Young adults clap and sing on a roadside during an outreach", "(max-width:760px) 70vw, 48vw", pos="60% 40%")
    return (f'<section class="yl" aria-labelledby="yl"><h2 id="yl"><span>Life at</span> <span>Youth Ablaze</span></h2><figure class="a">{a}</figure><figure class="b">{b}</figure>'
            f'<figure class="c"><video muted loop playsinline preload="none" poster="{D}chapel.webp" data-silent="{D}chapel.mp4" width="560" height="996" aria-label="Youth Ablaze in the LCC Youth Chapel: people speak, share the stage and listen"></video>'
            f'<button type="button" class="yl-h" aria-pressed="false">Pause</button></figure><p>Dance on the grass. Sing on the roadside. Same fire.</p></section>')


def discover():
    li = "".join(f'<li><div class="frame">{pic(n, "", "(max-width:760px) 100vw, 38vw")}{play(v, t + ", " + s)}</div><h3>{e(t)}</h3><p>{e(s)}, {d}</p></li>' for v, n, t, s, d in MORE)
    return f'<section class="ym" aria-labelledby="ym"><h2 id="ym">Watch and discover</h2><ul>{li}</ul></section>'
