"""Home Churches: one journey, from the whole earth to a neighbourhood in Nakuru.
The zones, the form's choices and the map's data are filled in by private/homes.php, here and again each time the page is asked for."""
import glob
import json
import pathlib
import re
import shutil
import subprocess
from departments_page import field
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = '\n<link rel="stylesheet" href="assets/css/homes.css">'
JS = '\n<script src="assets/js/homes.js" defer></script>'
DESC = "Find a Home Church near you in Nakuru. Explore the 15 zones of Life Celebration Centre (LCC), from Freehold to Ngata, and ask to join the one closest to home."
AR = '<svg class="hm-ar" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'


def pic(base, alt, sizes, pos="", eager=False):
    L = sorted((int(re.search(r"-(\d+)\.webp$", f)[1]), f.replace("\\", "/")) for f in glob.glob(f"assets/img/{base}-*.webp", root_dir=ROOT) if re.search(re.escape(base.split("/")[1]) + r"-\d+\.webp$", f))
    w, h = Image.open(ROOT / L[-1][1]).size
    st = f' style="object-position:{pos}"' if pos else ""
    return f'<img src="{L[-1][1]}" srcset="{", ".join(f"{f} {n}w" for n, f in L)}" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}"{st} {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">'


WAYS = [("Fellowship", "Growing meaningful relationships and sharing life together.", "serve/w-table", "Women and children share food around an outdoor table", "50% 40%"),
        ("Prayer", "Coming together in prayer, encouragement and support.", "serve/o-pray", "Friends pray together in a close circle, arms around each other", "45% 40%"),
        ("Growing in Faith", "Learning, reflecting on Scripture and growing spiritually.", "loop-journey/notes", "People read their Bibles and take notes together", "30% 40%"),
        ("Belonging", "Finding a community where people are welcomed and connected.", "serve/o-embrace", "Two women greet each other with a wide smile and a hug", "26% 40%")]


def render(C, when):
    n = len([z for z in json.loads((ROOT / "data/home-churches.json").read_text(encoding="utf-8")) if z["status"] == "published"])
    ways = "".join(f'<li><figure>{pic(p, alt, "(max-width:760px) 62vw, 26vw", pos)}</figure><b aria-hidden="true">{i:02d}</b><h3>{t}</h3><p>{x}</p></li>' for i, (t, x, p, alt, pos) in enumerate(WAYS, 1))
    return f"""<div class="hm">
<section class="hm-open" aria-labelledby="h">
 <div class="hm-say"><h1 id="h"><span>Church is more than a place.</span> <em>It’s a family.</em></h1>
 <p class="hm-lead">Across Nakuru, Life Celebration Centre gathers in homes and neighbourhoods, building relationships, growing in faith and sharing life together. Discover a Home Church close to you.</p>
 <p class="hm-act"><a class="btn hm-red" href="#explore" data-explore>Explore Home Churches</a><a class="hm-go" href="#explore" data-near>Find a Community Near Me{AR}</a></p></div>
 <figure class="hm-ring" data-ring>{pic("six/youth-ring", "Seen from above, young people from the church hold hands in one great ring on the grass", "(max-width:760px) 86vw, 46vw", "50% 45%", True)}</figure>
</section>

<section class="hm-stage" id="explore" aria-labelledby="ex" data-at="map" tabindex="-1">
 <div class="hm-map" data-map></div>
 <div class="hm-fly" data-fly hidden><p class="hm-where" role="status"><b data-where>Earth</b><span data-what>One church.</span></p>
  <ol class="hm-steps" aria-hidden="true"><li>Earth</li><li>Africa</li><li>Kenya</li><li>Nakuru</li><li>Home Churches</li></ol>
  <p class="hm-act"><button type="button" class="btn hm-red" data-start>Explore the map</button><button type="button" class="hm-go" data-skip>Skip intro</button></p></div>
 <div class="hm-panel" data-panel>
  <button type="button" class="hm-grip" data-grip aria-expanded="false" aria-controls="hm-all"><span class="sr-only">Show or hide the list</span></button>
  <div class="hm-find" data-find>
   <h2 id="ex">Closer than you think.</h2><p class="hm-sub">Discover the Home Church communities serving neighbourhoods across Nakuru.</p>
   <div class="hm-tools"><label class="hm-q"><span class="sr-only">Search by zone or neighbourhood</span><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500"/></svg><input type="search" data-q placeholder="Your neighbourhood" autocomplete="off" enterkeyhint="search"></label>
   <button type="button" class="hm-near" data-near><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.200-7-11.500a7 7 0 0 1 14 0C19 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.300"/></svg>Find a Home Church Near Me</button></div>
   <div class="hm-tog" role="group" aria-label="Show the zones as"><button type="button" data-view="map" aria-pressed="true">Map</button><button type="button" data-view="list" aria-pressed="false">List</button></div>
   <p class="hm-tell" data-tell role="status"></p>
   <div class="hm-scroll" id="hm-all"><ol class="hm-list" data-list></ol><p class="hm-none" data-none hidden>We could not find that name. Try a nearby estate, or <a href="#join" data-join="any">tell us where you live</a> and we will help you choose.</p></div>
  </div>
  <article class="hm-zone" data-zone-panel hidden aria-labelledby="hm-zn"></article>
 </div>
 <div class="hm-ctl" data-ctl hidden><button type="button" data-in aria-label="Move closer"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></button><button type="button" data-out aria-label="Move further away"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg></button><button type="button" data-reset aria-label="Show every zone"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button><button type="button" data-again aria-label="Watch the journey from Earth again"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17"/></svg></button></div>
 <p class="hm-note"><span class="hm-nt">Markers show each neighbourhood area, not a meeting address.</span> <span>Earth: NASA. Map: <a href="https://www.openstreetmap.org/copyright" rel="noopener" target="_blank">© OpenStreetMap contributors</a></span></p>
</section>

<section class="hm-why" aria-labelledby="w"><h2 id="w">Faith grows stronger when we <em>grow together.</em></h2>
 <div class="hm-why-t"><p class="hm-lead">Home Churches create space for fellowship, prayer, encouragement and spiritual growth. They bring the life of the church closer to where people live, helping relationships grow beyond Sunday gatherings.</p>
 <p class="hm-wed"><b>Wednesdays, {when}</b> Bible study in small groups, led by Rev. Gabriel Ngugi, Associate Pastor. Call <a href="tel:+254721723924">0721 723 924</a>.</p></div>
 <figure class="hm-c1">{pic("loop-journey/friends", "Two women talk and laugh as they walk with their Bibles", "(max-width:760px) 70vw, 36vw", "50% 30%")}</figure><figure class="hm-c2">{pic("serve/d-tablecups", "Women share food and conversation at a long table", "(max-width:760px) 40vw, 18vw", "50% 40%")}</figure></section>

<section class="hm-ways" aria-labelledby="y"><h2 id="y">What we share</h2><svg class="hm-path" viewBox="0 0 1200 420" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M-20 250C120 60 260 80 340 200S520 400 640 260 820 40 930 160 1080 340 1230 180"/></svg><ol>{ways}</ol></section>

<section class="hm-end" aria-labelledby="e"><figure>{pic("six/youth-circle", "People from the church sit in a circle on the grass under the trees", "100vw", "50% 60%")}</figure><div><h2 id="e">There’s a place for you.</h2><p class="hm-lead">Wherever you are in Nakuru, take the next step towards finding a community to grow, pray and walk through life with.</p>
 <p class="hm-act"><a class="btn hm-red" href="#explore">Find Your Home Church</a><a class="btn hm-line" href="#join" data-join="any">Get Connected with LCC</a></p><p class="hm-host">Could your home host one? <a href="contact.html">Talk to the church office</a></p></div></section>

<dialog class="hm-dlg" id="join" aria-labelledby="jt"><button type="button" class="hm-x" data-close aria-label="Close"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>
 <form class="hm-form" action="api/submit.php" method="post" novalidate aria-labelledby="jt"><input type="hidden" name="type" value="home"><input type="hidden" name="wish" value="join"><div class="hm-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <h2 id="jt" tabindex="-1">Join a Home Church</h2><p class="hm-for" data-for hidden></p>
  <div class="sv-f" data-pickzone><label for="hm-zone">Home Church zone <b class="rq">*</b></label><select id="hm-zone" name="zone" required aria-describedby="hm-zone-e"></select><p class="sv-e" id="hm-zone-e"></p></div>
  {field("hm-name", "name", "Full name", req=1, auto="name", mx=100)}
  <div class="hm-two">{field("hm-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("hm-email", "email", "Email", auto="email", typ="email", mx=120)}</div>
  <div class="hm-two">{field("hm-place", "place", "Your neighbourhood", mx=80)}
  <div class="sv-f"><label for="hm-by">Best way to reach you <b class="rq">*</b></label><select id="hm-by" name="contact_by" required aria-describedby="hm-by-e"><option value="call">Phone call</option><option value="sms">Text message</option><option value="whatsapp">WhatsApp</option><option value="email">Email</option></select><p class="sv-e" id="hm-by-e"></p></div></div>
  {field("hm-msg", "message", "Message", mx=800, area=3)}
  <p class="hm-priv">Read only by the church. <a href="privacy.html">Privacy</a></p><p class="hm-status" role="alert"></p><button class="btn hm-red" type="submit"><span>Request to Join</span></button></form>
 <div class="hm-done" data-done hidden><svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29"/><path d="M20 33l8 8 17-18"/></svg><h2 tabindex="-1">Your request has been received.</h2><p class="hm-for" data-done-zone></p><p data-done-msg></p><button type="button" class="btn hm-line2" data-close>Back to the map</button></div></dialog>
<noscript><style>.hm-dlg{{display:block;position:static}}.hm-x{{display:none}}</style></noscript>
<script type="application/json" id="hm-data">[]</script>
</div>"""


def body(C, when):
    php = shutil.which("php") or "D:/xampp/php/php.exe"
    code = "require 'private/bootstrap.php'; require 'private/homes.php'; echo hm_fill(stream_get_contents(STDIN), array_values(array_filter(array_map(function ($z, $i) { $z['n'] = $i + 1; return $z; }, $a = lcc_store_seed('homes'), array_keys($a)), function ($z) { return $z['status'] === 'published'; })));"
    return subprocess.run([php, "-r", code], cwd=ROOT, check=True, capture_output=True, input=render(C, when).encode("utf-8")).stdout.decode("utf-8")
