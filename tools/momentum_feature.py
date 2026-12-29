"""The Momentum feature on the Ministries page: a strip of film that climbs one long arc, the sign of Momentum's own page.
Styles: tools/about.src.css (section 5). Movement: assets/js/about.js. Photographs, sources and wording: research/momentum-feature/RECORD.md.
The people pictured came to the LCC Singles Dinner. Do not caption them as members of Momentum."""
from found_pages import GO, e

D = "assets/img/momentum/"
# name, small and large width, width in film heights, focus, alt, film-edge print
# The client's own album, "Singles Dinner", April 2025. 1.3986 shows the whole 3:2 photograph once the arc widens it.
FILM = [
    ("dinner-friends", 460, 1000, 1.3986, "50% 50%", "Four friends eat and talk around a table with flowers", "Friendship"),
    ("dinner-above", 460, 1000, 1.3986, "50% 50%", "Five people share a meal at a round table, seen from above", ""),
    ("dinner-company", 460, 1000, 1.3986, "50% 50%", "Friends eat together at a long evening table, with more tables behind them", ""),
    ("dinner-hall", 460, 1000, 1.3986, "50% 50%", "The hall from above, with groups of people eating at white tables", "One table after another"),
    ("dinner-talk", 460, 1000, 1.3986, "50% 50%", "Three women sit together at a table and listen, one smiling", "Good conversation"),
    ("dinner-table", 460, 1000, 1.3986, "50% 50%", "Four people eat together under violet light", ""),
    ("dinner-shared", 460, 1000, 1.3986, "50% 50%", "A table of friends shares a meal, with flowers and water between them", ""),
]
GAP = .035  # in film heights


def _size(n, w):
    from PIL import Image
    from found_pages import ROOT
    return Image.open(ROOT / f"{D}{n}-{w}.webp").size


def feature():
    li, p, k = "", 0, 0
    for n, a, b, w, pos, alt, edge in FILM:
        W, H = _size(n, b)
        k += bool(edge)
        mark = f'<span class="mm-e"><i>{k}</i>{e(edge)}</span>' if edge else ""
        # the film climbs to the right, so later photographs stand further down the arc
        li += (f'<li style="--p:{-(p + w / 2):.3f};--w:{w}"><img src="{D}{n}-{a}.webp" srcset="{D}{n}-{a}.webp {a}w, {D}{n}-{b}.webp {b}w" sizes="(max-width:760px) {round(w * 52)}vw, {round(w * 22)}vw"'
               f' alt="{e(alt)}" width="{W}" height="{H}" style="object-position:{pos}" loading="lazy" decoding="async">{mark}</li>')
        p += w + GAP
    ring = lambda cx, cy, r, h, c: (f'<svg class="{c}" viewBox="0 0 {1440 if c == "l" else 390} {700 if c == "l" else 460}" aria-hidden="true" focusable="false"><g transform="translate({cx} {cy})"><circle r="{r}" stroke-width="{h * 1.3:.0f}"/>'
                                    + "".join(f'<circle class="h" r="{q:.0f}" style="--q:{q:.0f}px"/>' for q in (r + h * .578, r - h * .578)) + "</g></svg>")
    return f"""<section class="mm" id="momentum" aria-labelledby="mm-h" data-mm style="--len:{p - GAP:.3f}">
 <div class="mm-h"><p>LCC community, adult fellowship</p><h2 id="mm-h">Momentum</h2></div>
 <div class="mm-film">{ring(1250, 2290, 2000, 290, "l")}{ring(350, 1062, 820, 180, "s")}<ul aria-label="People share a meal at an LCC dinner">{li}</ul></div>
 <div class="mm-t"><p class="mm-who">Adults aged 31 and above who are not married.</p>
 <div><p>Good company, open Bibles and honest prayer, for the life you are living now.</p><p><a class="mm-go" href="momentum.html">Discover Momentum{GO}</a></p><p class="mm-n">Photographs from an LCC dinner, April 2025.</p></div></div>
</section>"""
