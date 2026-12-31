"""The Rehabilitation programme's photographic section: the Thursday class, gathered.

Design language borrowed from the Breez hotel project's "Gallery — The garden" chapter (06.2):
a dark, warm, centred kicker + heading + subhead, above a continuously moving row of portrait
photographs. Studied read-only on the published Breez site; nothing in that project was touched.
Reused here is the composition only — colours, type and the moving mechanism are LCC's own
(the same continuous-strip engine already proven on the homepage's Home Churches section).

Photographs: four of the thirteen supplied on 31 Dec 2026, chosen because they are wide,
distant shots of the room and the circle of chairs, where no one's face is the clear subject —
not the closer photographs in the same set, which show people distinctly enough to be
recognised. Record: research/rehab-gallery/REPORT.md.
Styles: assets/css/recovery-gallery.css. Script: assets/js/recovery-gallery.js.
"""
CSS = '\n<link rel="stylesheet" href="assets/css/recovery-gallery.css">'
JS = '\n<script src="assets/js/recovery-gallery.js" defer></script>'

PICS = [
    ("rh-gather-3", "The circle of chairs fills the hall on a Thursday evening"),
    ("rh-gather-1", "Church members gather in a wide circle for the Thursday class"),
    ("rh-gather-4", "A full circle of chairs, seen from across the hall"),
    ("rh-gather-2", "The group sits together under the hall's high roof"),
]


def gallery():
    p = "assets/img/recovery/"
    cards = "".join(
        f'<li><figure><img src="{p}{k}-840.webp" srcset="{p}{k}-420.webp 420w, {p}{k}-840.webp 840w" sizes="(max-width:760px) 46vw, 240px" width="840" height="1176" alt="{a}" loading="lazy" decoding="async"></figure></li>'
        for k, a in PICS
    )
    return f"""<section class="rhg" aria-labelledby="rhg-h" data-rhg>
 <div class="rhg-head"><span class="rhg-k">The Thursday class</span><h2 id="rhg-h">A new <em>beginning.</em></h2><p class="rhg-sub">Every Thursday, people gather in this hall to share a meal, hear God’s word, and begin again together.</p></div>
 <div class="rhg-w" tabindex="-1"><ul class="rhg-t">{cards}</ul></div>
 <button type="button" class="rhg-hold" data-hold hidden><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/></svg><span>Pause the photographs</span></button>
</section>"""
