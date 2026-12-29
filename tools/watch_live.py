"""WATCH LIVE: the one invitation to the online church (homepage section and watch.html). Styles: assets/css/watch-live.css.
The online church itself is a separate app in online-church/ and must be published at URL together with these pages."""
URL = "https://live.lcc.germaineinstitute.ac.ke/"
CSS = '\n<link rel="stylesheet" href="assets/css/watch-live.css">'
SAY = "Join us online for worship, the Word and fellowship. Wherever you are, you are welcome at Life Celebration Centre."


def section(h="h2", lazy=True):
    return f"""<section class="wl-now{'' if h == 'h2' else ' wl-page'}" aria-labelledby="live-h">
 <img src="assets/img/serve/watch-live-1022.webp" srcset="assets/img/serve/watch-live-640.webp 640w, assets/img/serve/watch-live-1022.webp 1022w" sizes="(max-width:760px) 100vw, 58vw" width="1022" height="952" alt="Women in white lead worship at the front of the church"{' loading="lazy"' if lazy else ' fetchpriority="high"'} decoding="async">
 <div class="wrap wl-in"><{h} id="live-h">Watch live</{h}><p>{SAY}</p><a class="wl-go" href="{URL}">Watch live <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg></a></div>
</section>"""
