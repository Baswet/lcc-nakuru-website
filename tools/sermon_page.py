"""Sermons page below its hero, and the homepage "Watch & worship" band. Both are built from data/content.json "videos";
assets/js/sermons.js then asks api/sermons.php (Sermon Manager) and redraws with these same templates if anything has changed."""
import datetime, json
from event_stage import fill, small

CATS = {"sermon": "Messages", "service": "Sunday services", "praise": "Praise Express", "special": "Special services", "worship": "Worship", "conference": "Conference", "story": "Stories"}
PLAY = '<svg class="st-tri" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>'
FILM = 'href="https://www.youtube.com/watch?v={{id}}" data-film="{{id}}" data-title="{{title}}" rel="noopener" target="_blank"'

FIRST = f"""<a class="wx-f" {FILM}><img src="{{{{lead}}}}" alt="" width="1280" height="720" decoding="async" data-alt="{{{{mid}}}}"><span class="wx-p">{PLAY}</span><span class="sr-only">Play video: {{{{title}}}}</span></a>
<div class="wx-ft"><p class="wx-when"><b>{{{{day}}}}</b><span>{{{{month}}}}<br>{{{{year}}}}</span></p><h2 id="wx-1">{{{{base}}}}</h2>{{{{#speaker}}}}<p class="wx-by">{{{{speaker}}}}</p>{{{{/speaker}}}}{{{{#description}}}}<p>{{{{description}}}}</p>{{{{/description}}}}
<p class="wx-go"><a class="btn btn-sun" {FILM}>Play this message</a><a class="btn btn-ghost-light" href="YOUTUBE" rel="noopener" target="_blank">More on YouTube</a></p>{{{{#len}}}}<p class="wx-len">{{{{len}}}}</p>{{{{/len}}}}</div>"""
RECENT = f"""<li><a {FILM}><span class="wx-s"><img src="{{{{scene}}}}" alt="" width="480" height="270" loading="lazy" decoding="async" data-alt="{{{{mid}}}}"><i>{PLAY}</i>{{{{#len}}}}<em>{{{{len}}}}</em>{{{{/len}}}}</span><time datetime="{{{{date}}}}">{{{{day}}}} {{{{month}}}}</time><b>{{{{base}}}}</b>{{{{#who}}}}<small>{{{{who}}}}</small>{{{{/who}}}}<span class="sr-only"> (play video)</span></a></li>"""
ROW = f"""<li data-cat="{{{{category}}}}" data-find="{{{{find}}}}"{{{{off}}}}><a {FILM}><span class="wx-s"><img src="{{{{low}}}}" alt="" width="320" height="180" loading="lazy" decoding="async"><i>{PLAY}</i></span><span class="wx-t"><b>{{{{title}}}}</b><small>{{{{note}}}}</small></span><span class="sr-only"> (play video)</span></a></li>"""
SHOT = """<div class="frame"><img src="{{pic}}" alt="" width="{{w}}" height="{{h}}" loading="lazy" decoding="async" data-alt="{{mid}}" data-frame="{{frame}}"><button class="play" type="button" data-yt="{{id}}" aria-label="Play video: {{base}}, {{day}} {{month}} {{year}}"></button>{{#len}}<span class="wt-len">{{len}}</span>{{/len}}</div>"""
LEAD = f"""<figure class="video wt-lead">{SHOT}<figcaption><time datetime="{{{{date}}}}">Newest message, <b>{{{{day}}}} {{{{month}}}} {{{{year}}}}</b></time><h3>{{{{base}}}}</h3><p>{{{{by}}}}</p></figcaption></figure>"""
LINE = f"""<li class="video"><time datetime="{{{{date}}}}"><b>{{{{day}}}}</b>{{{{month}}}}</time><div class="wt-say"><h3>{{{{base}}}}</h3>{{{{#who}}}}<p>{{{{who}}}}</p>{{{{/who}}}}</div>{SHOT}</li>"""
KEYS = ("id", "title", "speaker", "category", "date", "minutes", "description", "thumb", "moment")


def esc(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace('="{{', '=\\u0022{{').replace('=\\"{{', '=\\u0022{{')


def mark(V):
    """A short fingerprint of the published records. mark() in sermons.js gives the same number for the same records."""
    h = 2166136261
    for c in "\n".join("|".join(str(v.get(k) or "") for k in KEYS) + ("|1" if v.get("featured") else "|0") for v in V).encode("utf-8"):
        h = (h ^ c) * 16777619 & 0xFFFFFFFF
    return str(h)


def order(V):
    return sorted((v for v in V if v.get("status", "published") == "published"), key=lambda v: (v["date"], v.get("order", 0)), reverse=True)


def sundays(V):
    """One message for each date, newest first; in one day the first in the list stands for it."""
    seen, out = set(), []
    for v in V:
        if v["category"] in ("sermon", "service") and v["date"] not in seen:
            seen.add(v["date"]); out.append(v)
    return out


def view(v, i=0, lead=False):
    d, m, s = datetime.date.fromisoformat(v["date"]), int(v.get("minutes") or 0), v.get("speaker") or ""
    y = f"https://i.ytimg.com/vi/{v['id']}/"
    f, t, who = v.get("moment"), v.get("thumb") or "", "" if s and s in v["title"] else s
    date = f"{d.day} {d:%b} {d.year}"
    return {**{k: v.get(k) or "" for k in KEYS}, "big": t or y + "maxresdefault.jpg", "lead": t or y + (f"maxres{f}.jpg" if f else "maxresdefault.jpg"), "scene": small(t) or y + (f"maxres{f}.jpg" if f else "hqdefault.jpg"), "mid": small(t) or y + "hqdefault.jpg", "low": small(t) or y + "mqdefault.jpg", "base": v["title"].split(" · ")[0], "who": who,
            "day": str(d.day), "month": f"{d:%B}", "year": str(d.year), "len": " ".join(x for x in (f"{m // 60} h" if m > 59 else "", f"{m % 60} min" if m % 60 else "") if x),
            "find": f"{v['title']} {s} {v.get('series') or ''}".lower().strip(), "note": " · ".join(x for x in (who, CATS[v["category"]], date) if x), "off": "" if i < 12 else " hidden",
            "by": " · ".join(x for x in (who, "Sunday service" if v["category"] == "service" else "Message") if x), "pic": (t or y + "maxresdefault.jpg") if lead else small(t) or y + "mqdefault.jpg",
            "w": "1280" if lead else "320", "h": "720" if lead else "180", "frame": "" if t else y + ("maxres2.jpg" if lead else "mq2.jpg")}


def row(t, v):
    return fill(t.replace("{{off}}", v["off"]), v)


def band(C):
    V = order(C["videos"]); M = sundays(V)[:5]
    data = esc({"mark": mark(V), "lead": LEAD, "line": LINE})
    return (f'<div class="wt" data-watch>{fill(LEAD, view(M[0], lead=True))}<div class="wt-more"><h3 class="wt-h">Sundays before</h3><ol>{"".join(fill(LINE, view(v)) for v in M[1:])}</ol></div></div>'
            f'<script type="application/json" data-sermons>{data}</script>')


COLS = [("sermon", "Messages", "Preaching and teaching", "vOY1KQTa7A0", "a"), ("service", "Sunday services", "First and Second Service, from start to finish", "iHh3K3p36Y8", "b"), ("worship", "Worship", "One Accord Ministers and guests", "20Fv5KWwnww", "c"), ("conference", "Conference", "Cutting Edge sessions", "5uGdOfLn0gw", "d")]


def below(C):
    yt = C["social"]["youtube"]; V = order(C["videos"]); S = sundays(V); first = next((v for v in V if v.get("featured")), S[0])
    n = {k: sum(v["category"] == k for v in V) for k in CATS}
    recent = [v for v in S if v["id"] != first["id"] and v["date"] != first["date"]][:8]
    one = FIRST.replace("YOUTUBE", yt)
    cols = "".join(f'<li class="wx-{a}"><a href="#library" data-pick="{k}"><img src="https://i.ytimg.com/vi/{i}/maxres2.jpg" alt="" width="1280" height="720" loading="lazy" decoding="async"><span><b>{t}</b><small>{s}</small><em data-n="{k}">{n[k]}</em></span><span class="sr-only"> videos. Show them in the library</span></a></li>' for k, t, s, i, a in COLS)
    tabs = "".join(f'<button type="button" data-show="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t}<sup data-n="{k}">{c}</sup></button>' for k, t, c in [("all", "All", len(V))] + [(k, t, n[k]) for k, t in CATS.items()])
    data = esc({"mark": mark(V), "first": one, "recent": RECENT, "row": ROW, "cats": CATS})
    return f"""<section class="st wx-one" aria-labelledby="wx-1" data-first>{fill(one, view(first))}</section>
<section class="st wx-cols" aria-labelledby="wx-2"><h2 id="wx-2">Start with what you need</h2><ul>{cols}</ul></section>
<section class="st wx-rec" aria-labelledby="wx-3" data-rail><div class="wx-h"><h2 id="wx-3">Recent messages</h2><p><button type="button" data-by="-1" aria-label="Newer messages"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-by="1" aria-label="Older messages"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></p></div><ol tabindex="0" aria-label="Recent messages" data-recent>{"".join(fill(RECENT, view(v)) for v in recent)}</ol></section>
<section class="st wx-lib" id="library" aria-labelledby="wx-4" data-library><div class="wx-h"><div><h2 id="wx-4">Every message</h2><p>Find a message, revisit a service or explore teachings from LCC.</p></div><div class="wx-q"><label for="q">Search by title or speaker</label><input id="q" type="search" autocomplete="off"></div></div>
<div class="wx-tabs" role="group" aria-label="Filter messages">{tabs}</div><p class="wx-count" aria-live="polite" data-count>Showing {min(12, len(V))} of {len(V)}</p>
<ul class="wx-list" data-list>{"".join(row(ROW, view(v, i)) for i, v in enumerate(V))}</ul><p class="wx-none" data-none hidden>Nothing matches that search. Try another word, or choose All.</p><p class="wx-more"><button class="btn" type="button" data-more>Show more</button></p></section>
<section class="st wx-end" aria-labelledby="wx-5"><h2 id="wx-5">New messages arrive on our YouTube channel every week.</h2><p><a class="btn btn-sun" href="{yt}" rel="noopener" target="_blank">Visit the channel</a></p></section>
<script type="application/json" data-sermons>{data}</script>"""
