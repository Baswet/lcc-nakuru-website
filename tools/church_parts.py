"""Sections built from the LCC Information Brochure (received 29 December 2026): history, leadership structure,
the week, phone numbers and ways to give. Evidence for every line: research/BROCHURE-EXTRACTION.md.
CSS: research/serve-concepts/church.src.css, compiled into assets/css/serve.css."""
import html
import prayer_page

e = lambda s: html.escape(str(s), quote=True)
tel = lambda n: "+254" + n.replace(" ", "")[1:]

PHONES = [("Front office", "0784 613 898"), ("Pastor in charge of small groups", "0721 723 924"), ("Truth TV", "0722 487 121")]

DEPTS = [("ushering", "Ushering"), ("one-accord", "One Accord Ministers"), ("protocols", "Protocol"), ("security", "Security"), ("media", "Media"), ("intercession", "Intercession")]
MINS = [("eagles", "Eagles", "Men"), ("daughters-of-faith", "Daughters of Faith", "Women"), ("youth-ablaze", "Youth Ablaze", "Youth"), ("kingdom-kids", "Kingdom Kids", "Sunday school"), ("mission-and-discipleship", "Evangelism, Mission and Discipleship", "EDM")]


def history():
    p = "assets/img/events/thanksgiving-hall"
    return f"""<div class="sv ch"><section class="ch-hist" aria-labelledby="ch-h" data-in>
 <div class="ch-say"><h2 id="ch-h">It began in the <em>Old Town Hall</em></h2><p class="dq-lead">Bishop Dr. Mark Kariuki founded the church in Nakuru in 1983. It later moved to Freehold, where the Life Celebration family gathers today on Kariba Road.</p></div>
 <figure><img src="{p}-2000.webp" srcset="{p}-800.webp 800w, {p}-1200.webp 1200w, {p}-2000.webp 2000w" sizes="100vw" width="2000" height="1333" alt="The congregation fills the hall at Life Celebration Centre on Thanksgiving Sunday 2026" loading="lazy" decoding="async"></figure>
 <ol><li><b>1983</b><span>Founded by Bishop Dr. Mark Kariuki at the Old Town Hall</span></li><li><b>1991</b><span>The church buys its own land in Freehold</span></li><li><b>Today</b><span>A place of growth, care and transformation, led by Rev. Elijah Mwangi</span></li></ol>
</section></div>"""


def structure(C):
    d = "".join(f'<li><a href="department-{s}.html">{e(n)}</a></li>' for s, n in DEPTS)
    m = "".join(f'<li><a href="ministries.html#{s}">{e(n)}</a> <small>{e(k)}</small></li>' for s, n, k in MINS)
    return f"""<div class="sv ch"><section class="ch-org" aria-labelledby="ch-o" data-in>
 <div class="ch-top"><h2 id="ch-o">How we are led</h2><p><b>Rev. Elijah Mwangi</b><span>Lead Pastor</span></p></div>
 <i class="ch-beam" aria-hidden="true"></i>
 <div class="ch-bays">
  <section aria-labelledby="ch-a"><h3 id="ch-a">Departments and programmes</h3><p>Led by Rev. Eric Haga, Associate Pastor</p><ul>{d}</ul></section>
  <section aria-labelledby="ch-b"><h3 id="ch-b">Ministries</h3><p>Each led by the head of its section</p><ul>{m}</ul></section>
  <section aria-labelledby="ch-c"><h3 id="ch-c">Small groups</h3><p>Led by Rev. Gabriel Ngugi, Associate Pastor</p><ul><li><a href="home-churches.html">Home churches</a></li><li><span>Clusters</span></li></ul><p class="ch-meet"><b>Wednesdays</b>Bible study cells meet in homes, {prayer_page.when(C, "home-churches")}. To find one, call <a href="tel:{tel(PHONES[1][1])}">{PHONES[1][1]}</a>.</p></section>
 </div>
 <p class="dq-small">Hospitality and Offering serve alongside these teams. <a href="departments.html">See every department</a></p>
</section></div>"""


def _slot(p):
    """One weekday from prayer.programmes in data/content.json (the only place these times are kept)."""
    (t, m), rest = prayer_page.clock(p["sessions"][0][0]), p["sessions"][1:]
    more = "".join(f'<p class="ch-more">and {e(prayer_page.span(s))}</p>' for s in rest)
    name = f'<a href="{e(p["link"])}">{e(p["name"])}</a>' if p.get("link") else e(p["name"])
    return f'<li data-day="{e(p["day"])}"><h3>{e(p["day"])}</h3><p class="ch-t"><b>{t}</b><span>{m} to {" ".join(prayer_page.clock(p["sessions"][0][1]))}</span></p>{more}<p class="ch-n">{name}</p><p>{e(p["line"])}</p></li>'


def _name(s):
    return f'<a href="{e(s["link"])}">{e(s["name"])}</a>' if s.get("link") else e(s["name"])


def week(C):
    sun = [s for s in C["services"]["items"] if s["day"] == "Sunday"]
    big = "".join(f'<p class="ch-t"><b>{e(s["time"].split(" ")[0])}</b><span>{e(s["time"].split(" ")[1])} to {e(s["time"].split(" – ")[-1])}</span></p><p class="ch-n">{_name(s)}</p>' for s in sun)
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    wk = sorted((p for p in prayer_page.progs(C) if p["kind"] == "weekly" and p["day"] in days), key=lambda p: days.index(p["day"]))
    am = "".join(_slot(p) for p in wk if p["sessions"][0][0] < "12:00")
    pm = "".join(_slot(p) for p in wk if p["sessions"][0][0] >= "12:00")
    front = PHONES[0][1]
    return f"""<div class="sv ch"><section class="ch-week" id="week" aria-labelledby="ch-w" data-week>
 <div class="ch-wh"><h2 id="ch-w">Our week <em>together</em></h2><p>Sunday is only the beginning. There is a place to pray, learn and be with others on most days.</p></div>
 <div class="ch-days"><ul class="ch-am" aria-label="Sunday, and weekday mornings"><li data-day="Sunday"><h3>Sunday</h3>{big}</li>{am}</ul>
 <ul class="ch-pm" aria-label="Evenings">{pm}</ul></div>
 <p class="dq-small">Midweek times can change. Coming for the first time? Call the front office on <a href="tel:{tel(front)}">{front}</a>.</p>
</section></div>"""


def phones():
    li = "".join(f'<li><span>{e(n)}</span><a href="tel:{tel(p)}">{e(p)}</a></li>' for n, p in PHONES if n != "Front office")  # taken off Contact at the church's request, 29 December 2026
    return f'<div class="sv ch"><section class="ch-tel" aria-label="Other church numbers"><ul>{li}</ul></section></div>'
