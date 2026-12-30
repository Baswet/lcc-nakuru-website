"""Homepage: "Faith grows together." A moving photographic strip that leads to Home Churches.
Styles: assets/css/fellowship.css. Behaviour: assets/js/fellowship.js. Record: research/home-churches/STRIP.md.

Every photograph is of real LCC church life. None is of a home church meeting: LCC has not supplied one, so no caption says so.
When it does, put the new pictures first in HANG and say where they were taken.
"""
import json
from pathlib import Path

from found_pages import e

ROOT = Path(__file__).resolve().parent.parent
CSS = '\n<link rel="stylesheet" href="assets/css/fellowship.css">'
JS = '\n<script src="assets/js/fellowship.js" defer></script>'
T, V, J = "assets/img/together/", "assets/img/serve/", "assets/img/loop-journey/"

# the hanging, left to right: columns of one or two pictures. (small file, its width, large file, its width, height, shape, focus, caption, description)
HANG = [
    ("a", [(T + "seated-520.webp", 520, T + "seated-l.webp", 1200, 800, "50% 60%", "Room on the bench", "Five church members sit close together on a bench outside, talking and laughing")]),
    ("b", [(V + "o-friends-500.webp", 500, V + "o-friends-780.webp", 780, 654, "50% 30%", "Tea, and good company", "Two women smile at a table, one with both thumbs up"),
           (J + "hands-900.webp", 900, J + "hands-2048.webp", 2048, 1372, "50% 30%", "Glad you came", "Two women shake hands warmly outside the church")]),
    ("c", [(V + "o-embrace-800.webp", 800, V + "o-embrace-1600.webp", 1600, 1441, "45% 30%", "Good to see you", "Two women hold each other in a warm embrace")]),
    ("d", [(V + "w-table-800.webp", 800, V + "w-table-1700.webp", 1700, 1098, "50% 55%", "A shared table", "Church members gather around a table of food with a red checked cloth")]),
    ("e", [(V + "d-tablecups-700.webp", 700, V + "d-tablecups-1400.webp", 1400, 968, "50% 30%", "Breakfast together", "Church members eat together at a long table, with cups, plates and a book"),
           (J + "friends-600.webp", 600, J + "friends-1200.webp", 1200, 952, "50% 25%", "Laughter after the service", "Two women laugh together, one holding her Bible")]),
    ("f", [(V + "o-bowed-600.webp", 600, V + "o-bowed-1200.webp", 1200, 1279, "55% 30%", "Praying side by side", "A man and a woman stand with heads bowed in prayer")]),
    ("g", [(J + "circle-700.webp", 700, J + "circle-1500.webp", 1500, 920, "50% 60%", "A circle on the grass", "Teenagers sit in a circle on the grass around their leader")]),
    ("h", [(J + "notes-700.webp", 700, J + "notes-1300.webp", 1300, 739, "35% 50%", "Opening the Word", "Members read their Bibles and take notes"),
           (T + "youth-lunch-520.webp", 520, T + "youth-lunch-l.webp", 1200, 800, "50% 50%", "Lunch on the grass", "Young people sit together on the grass and share lunch")]),
    ("i", [(V + "w-women-800.webp", 800, V + "w-women-1800.webp", 1800, 1337, "50% 30%", "A conversation that matters", "Two women in white hold hands and talk")]),
]


def body():
    n, cols = 0, ""
    for k, pics in HANG:
        li = ""
        for s, sw, l, lw, lh, pos, cap, alt in pics:
            n += 1
            li += (f'<figure><a href="{l}" data-n="{n - 1}" aria-label="See it larger: {e(cap)}"><img src="{s}" srcset="{s} {sw}w, {l} {lw}w" sizes="(max-width:760px) 78vw, 46vw" width="{lw}" height="{lh}" alt="{e(alt)}" style="object-position:{pos}" loading="lazy" decoding="async" draggable="false"></a>'
                   f'<figcaption>{e(cap)}</figcaption></figure>')
        cols += f'<li class="hcx-{k}">{li}</li>'
    zones = len([z for z in json.loads((ROOT / "data/home-churches.json").read_text(encoding="utf-8")) if z.get("status") == "published"])
    words = {15: "Fifteen"}.get(zones, str(zones))
    return f"""<section class="hcx" aria-labelledby="hcx-h" data-hcx>
 <header><h2 id="hcx-h">Faith grows <em>together.</em></h2><p>Small gatherings. Meaningful friendships. A community growing together in God’s Word.</p><p class="hcx-go"><a class="btn" href="home-churches.html">Discover Home Churches</a></p></header>
 <div class="hcx-w" tabindex="-1"><ul class="hcx-t">{cols}</ul></div>
 <div class="hcx-foot"><p>{words} home church zones across Nakuru. <a href="home-churches.html#explore">Find the one near you</a></p><button type="button" data-hold hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path class="p" d="M8 5v14M16 5v14"/><path class="g" d="M8 5l11 7-11 7z"/></svg><span>Pause the photographs</span></button></div>
 <dialog class="hcx-box" aria-label="Photograph"><figure><img alt=""><figcaption></figcaption></figure><p><button type="button" data-step="-1" aria-label="The photograph before"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-step="1" aria-label="The next photograph"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button><a href="home-churches.html">Discover Home Churches</a><button type="button" data-shut aria-label="Close the photograph"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></p></dialog>
</section>"""
