"""The Momentum feature on the Ministries page: a strip of film that climbs one long arc, the sign of Momentum's own page.
Styles: tools/about.src.css (section 5). Movement: assets/js/about.js. Photographs, sources and wording: research/momentum-feature/RECORD.md.
The people pictured are the wider LCC family. Do not caption them as members of Momentum."""
from found_pages import GO, e

D = "assets/img/momentum/"
# name, small and large width, width in film heights, focus, alt, film-edge print
FILM = [
    ("friends", 460, 900, 1.42, "40% 20%", "Two women laugh together as they walk, one carrying books under her arm", "Friendship"),
    ("cups", 320, 600, .92, "60% 50%", "A hand holds a mug of tea at a shared table", ""),
    ("greeting", 460, 900, 1.36, "55% 40%", "A man and a woman shake hands warmly after a service", ""),
    ("reading", 300, 560, .84, "50% 45%", "Two women follow a sermon, one writing in a notebook with a small open book beside it", "Scripture"),
    ("notes", 360, 700, 1.06, "60% 50%", "Three men in suits write notes during a sermon", ""),
    ("prayer", 460, 900, 1.5, "56% 30%", "A man and a woman stand side by side with their heads bowed in prayer", "Prayer"),
    ("hands", 300, 560, .86, "50% 30%", "A woman prays with her eyes closed and her hands clasped", ""),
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
 <div class="mm-film">{ring(1250, 2290, 2000, 290, "l")}{ring(350, 1062, 820, 180, "s")}<ul aria-label="Friendship, Scripture and prayer at LCC">{li}</ul></div>
 <div class="mm-t"><p class="mm-who">Adults aged 31 and above who are not married.</p>
 <div><p>Good company, open Bibles and honest prayer, for the life you are living now.</p><p><a class="mm-go" href="momentum.html">Discover Momentum{GO}</a></p><p class="mm-n">Photographs from across the LCC family.</p></div></div>
</section>"""
