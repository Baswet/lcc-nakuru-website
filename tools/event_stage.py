"""The LCC Event Stage on the homepage. The banners live in the admin (Event Banner Manager); data/banners.json holds the first ones.
The page is built with those, then assets/js/stage.js asks api/banners.php and redraws with the same two templates if anything has changed."""
import datetime, html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = lambda s: html.escape(str(s or ""), quote=True)

SLIDE = """<div class="es-s k-{{kind}} t-{{tone}} x-{{transition}}" data-id="{{id}}" role="group" aria-roledescription="slide" aria-label="{{n}} of {{of}}: {{title}}" style="--f:{{focal}}">
<div class="es-art"><picture>{{#m}}<source media="(max-width:760px)" srcset="{{ms}} 700w, {{m}} 1080w" sizes="100vw">{{/m}}<img {{src}}="{{art}}" {{src}}set="{{arts}} 800w, {{art}} 1600w" sizes="(max-width:760px) 100vw, 58vw" alt="{{alt}}" decoding="async" draggable="false"></picture></div>
<div class="es-say"><p class="es-when"><time datetime="{{start}}"><b>{{d1}}</b>{{#m1}}<i>{{m1}}</i>{{/m1}}{{#d2}}<span>to</span><b>{{d2}}</b>{{/d2}}<i>{{m2}}</i></time></p>
<h3>{{title}}</h3>{{#theme}}<p class="es-theme">{{theme}}</p>{{/theme}}{{#description}}<p class="es-d">{{description}}</p>{{/description}}{{#where}}<p class="es-v">{{where}}</p>{{/where}}
{{#to}}<div class="es-cd" data-to="{{to}}" role="timer" aria-label="Time until {{title}}"><div><b>0</b><small>days</small></div><div><b>0</b><small>hours</small></div><div><b>0</b><small>minutes</small></div><div><b>0</b><small>seconds</small></div></div>{{/to}}<p class="es-now" hidden>Happening now</p>
<p class="es-go">{{#register_url}}<a class="btn es-a" href="{{register_url}}"{{rt}}>{{cta_label}}</a>{{/register_url}}{{#info_url}}<a class="btn es-b" href="{{info_url}}"{{it}}>{{info_label}}</a>{{/info_url}}{{#extra_url}}<a class="es-c" href="{{extra_url}}"{{et}}>{{extra_label}}</a>{{/extra_url}}</p></div></div>"""
TAB = """<li><button type="button" data-go="{{i}}"><span class="es-th k-{{kind}} t-{{tone}}"><img src="{{thumb}}" alt="" loading="lazy" decoding="async" style="object-position:{{focal}}"></span><b>{{title}}</b><small>{{when}}</small><i class="es-run"></i></button></li>"""


def fill(t, v):
    """The same small template rule as fill() in stage.js: {{#x}}...{{/x}} is kept when x has a value; {{x}} is escaped."""
    t = re.sub(r"\{\{#(\w+)\}\}(.*?)\{\{/\1\}\}", lambda m: m[2] if v.get(m[1]) else "", t, flags=re.S)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: v.get(m[1], "") if m[1] in ("rt", "it", "et") else e(v.get(m[1], "")), t)


def small(p):
    return re.sub(r"\.webp$", "-s.webp", p) if re.search(r"assets/(uploads|img/stage)/", p) else p


def ends(b):
    s, en, d = b["start_time"], b["end_time"], b["end"] or b["start"]
    t = datetime.datetime.fromisoformat(f"{d} {en or ('06:00' if s >= '18:00' else '23:59')}")
    return t + datetime.timedelta(days=1) if d == b["start"] and s and t.strftime("%H:%M") <= s else t


def view(b, i, n):
    a, z = (datetime.date.fromisoformat(x) for x in (b["start"], b["end"] or b["start"]))
    one, near = a == z, (a.year, a.month) == (z.year, z.month)
    ext = lambda u: ' rel="noopener" target="_blank"' if u.startswith("http") else ""
    kind = "poster" if b["poster"] and not b["desktop"] else "whole" if b.get("fit") == "whole" else "fill"
    art = b["desktop"] or b["poster"]
    mob = b["mobile"] if b["desktop"] else ""
    clock = lambda t: datetime.time.fromisoformat(t).strftime("%I:%M %p").lstrip("0").lower()
    when = f"{a.day} {a:%B %Y}" if one else f"{a.day} to {z.day} {z:%B %Y}" if near else f"{a.day} {a:%B} to {z.day} {z:%B %Y}"
    where = " ".join(x for x in ((clock(b["start_time"]) + "," if b["venue"] else clock(b["start_time"])) if b["start_time"] and one else "", b["venue"]) if x)
    return {**b, "i": str(i), "n": str(i + 1), "of": str(n), "kind": kind, "art": art, "arts": small(art), "m": mob, "ms": small(mob), "thumb": small(b["poster"] or b["desktop"]), "src": "src" if i == 0 else "data-src",
            "d1": str(a.day), "m1": "" if one or near else f"{a:%B}" + (f" {a.year}" if a.year != z.year else ""), "d2": "" if one else str(z.day), "m2": f"{z:%B %Y}", "when": when, "where": where,
            "to": f"{b['start']}T{b['start_time'] or '00:00'}:00+03:00" if b["countdown"] else "", "rt": ext(b["register_url"]), "it": ext(b["info_url"]), "et": ext(b["extra_url"])}


def stage():
    keep = ("created", "updated", "created_by", "updated_by", "status", "artwork", "show_from")
    now = datetime.datetime.now()
    L = [b for b in json.loads((ROOT / "data/banners.json").read_text(encoding="utf-8")) if b["status"] == "published" and ends(b) > now and (not b["show_from"] or b["show_from"] <= now.isoformat())]
    L.sort(key=lambda b: (not b["featured"], b["order"], b["start"]))
    V = [view(b, i, len(L)) for i, b in enumerate(L)]
    raw = json.dumps({"items": [{k: x for k, x in b.items() if k not in keep} for b in L], "slide": SLIDE, "tab": TAB}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace('="{{', '=\\u0022{{')
    slides = "".join(fill(SLIDE, v) for v in V).replace('class="es-s ', 'class="es-s on ', 1)
    return f"""<section class="es" id="events-stage" aria-labelledby="es-h" aria-roledescription="carousel" data-stage>
<div class="es-view">{slides}</div>
<div class="es-rail"><div class="es-bar"><h2 id="es-h">Coming up at LCC</h2><p class="es-ctl"><span class="es-n" aria-hidden="true"><b>1</b> / {len(V)}</span><button type="button" data-step="-1" aria-label="Previous event"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-hold aria-pressed="false" aria-label="Pause the events"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="a" d="M9 6v12M15 6v12"/><path class="b" d="M9 6l9 6-9 6z"/></svg></button><button type="button" data-step="1" aria-label="Next event"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></p></div>
<ol class="es-film">{"".join(fill(TAB, v) for v in V)}</ol></div><p class="sr-only" aria-live="polite" data-say></p>
<script type="application/json" data-seed>{raw}</script></section>"""
