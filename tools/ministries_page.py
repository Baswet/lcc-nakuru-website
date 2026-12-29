"""ministries.html: the six LCC ministries. Research, evidence and image sources: research/ministries-six/.

Names are the church's own and must not be changed. Dated facts come from LCC's Facebook page and
YouTube channel (see research/ministries-six/PROFILES.md); nothing here states a leader, age group or
weekly programme that LCC has not published.
"""
import html
import about_page, momentum_feature, prayer_page

e = lambda s: html.escape(str(s), quote=True)
D = "assets/img/six/"
GO = '<span aria-hidden="true">→</span>'
# file -> (small width, large width, height of the large file)
SIZE = {"eagles-two": (760, 1500, 1000), "eagles-talk": (480, 960, 740), "women-six": (760, 1500, 1000), "women-table": (480, 960, 563),
        "women-choir": (480, 960, 585), "youth-ring": (800, 1900, 1266), "youth-dance": (760, 1500, 1000), "youth-circle": (480, 960, 576),
        "kids-stage": (760, 1500, 984), "evan-market": (760, 1365, 2048), "evan-rider": (480, 960, 640), "evan-team": (480, 960, 640),
        "evan-street": (480, 960, 633), "evan-football": (480, 960, 393), "edm-truck": (800, 1900, 1178), "edm-hall": (480, 960, 640),
        "edm-notes": (480, 960, 442), "edm-baptism": (480, 960, 661)}


def pic(k, alt, sizes, eager=False, style=""):
    a, b, h = SIZE[k]
    name = 1500 if k == "evan-market" else b
    return (f'<img src="{D}{k}-{name}.webp" srcset="{D}{k}-{a}.webp {a}w, {D}{k}-{name}.webp {b}w" sizes="{sizes}" width="{b}" height="{h}" alt="{e(alt)}"'
            f'{f" style={chr(34)}{style}{chr(34)}" if style else ""}{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


ASK = lambda k, t: f'<a class="ms-ask" href="contact.html?about={k}#message">{t}&nbsp;{GO}</a>'
YT = lambda v, t: f'<a class="ms-link" href="https://www.youtube.com/watch?v={v}" rel="noopener" target="_blank">{t}</a>'
MOMENTS = [
    ("youth-circle", "A circle of teenagers sits under the trees, listening", "Teens retreat, August 2026"),
    ("women-choir", "Women in black tops and bright patterned skirts sing on stage", "Daughters of Faith seminar on prayer, 2024"),
    ("evan-football", "Two football teams shake hands before a match", "Sports evangelism, Rongai, September 2025"),
    ("eagles-talk", "Two men talk after a service, one holding a Bible", "After a Sunday service, 2026"),
    ("edm-notes", "People sit in rows writing in notebooks", "Taking notes in a service, 2026"),
    ("evan-team", "A leader in a blue vest gives directions to an outreach team", "The outreach team, Rongai, September 2025"),
]


def render(C, SO):
    conf, tel = C["conference"], C["contact"]
    kids = "".join(f'<i style="--r:{r}deg;--d:{d}">{c}</i>' if c != " " else " " for c, r, d in zip("Kingdom Kids", (-5, 3, -2, 4, -4, 2, 0, 0, 5, -3, 4, -5), range(12)))
    kids = '<span class="ms-w">' + kids.replace("</i> <i", '</i></span> <span class="ms-w"><i') + "</span>"  # a word never breaks between its letters
    moments = "".join(f'<li>{pic(k, a, "(max-width:760px) 74vw, 34vw")}<p>{e(c)}</p></li>' for k, a, c in MOMENTS)
    return f"""
{about_page.ribbon("h1")}

<section class="ms-why"><p>On Sunday we worship as one church. In a ministry, people learn <span class="ms-in">{pic("women-table", "", "160px")}</span> your name, pray for you, open the Bible with you <span class="ms-in">{pic("edm-notes", "", "160px")}</span> and trust you with something to do. You are welcomed. You grow. Then you help <span class="ms-in">{pic("evan-rider", "", "160px")}</span> somebody else belong.</p></section>

<section class="ms-eagles" id="eagles" data-ms>
 <h2>Eagles</h2>
 <figure>{pic("eagles-two", "Two men in suits talk in the church grounds", "(max-width:760px) 92vw, 56vw")}</figure>
 <div class="ms-t"><p class="ms-lead">The men of the church, learning to wait on God and rise.</p>
 <p>A man can carry a great deal and tell no one. Among the Eagles he finds brothers to pray with, teaching to build on, and strength for his home, his work and his church.</p>
 <p>The Eagles are the men’s fellowship across Deliverance Church. LCC hosted their national night of prayer in March 2024, and our Lead Pastor taught at the Eagles’ Conference in September 2025.</p>
 <blockquote><p>“They that wait upon the Lord shall renew their strength; they shall mount up with wings as eagles.”</p><cite>Isaiah 40:31</cite></blockquote>
 <p class="ms-do">{ASK("eagles", "Join the men")}{YT("PhaYhCGDP9M", "Watch the 2025 conference")}</p></div>
</section>

<section class="ms-dof" id="daughters-of-faith" data-ms>
 <div class="ms-t"><h2>Daughters <em>of Faith</em></h2>
 <p class="ms-lead">Women who pray for one another by name.</p>
 <p>Here a new mother, a student and a grandmother can sit at the same table. They open Scripture, carry each other’s burdens and call out the gifts God has placed in one another.</p>
 <p>At LCC the Daughters of Faith have met for prayer evenings, shared breakfasts and a seminar given wholly to prayer. They meet for prayer and fellowship on Tuesdays, {prayer_page.when(C, "daughters-of-faith")}.</p>
 <p class="ms-do">{ASK("daughters-of-faith", "Join the women")}{YT("mvx1lmkFNt8", "Watch the 2024 conference")}</p></div>
 <figure class="a">{pic("women-six", "Six women from LCC stand arm in arm, smiling", "(max-width:760px) 92vw, 52vw")}</figure>
 <figure class="b">{pic("women-table", "Women sing and clap beside tables laid for breakfast", "(max-width:760px) 60vw, 28vw")}<figcaption>Daughters of Faith breakfast, 2023</figcaption></figure>
</section>

<section class="ms-youth" id="youth-ablaze" data-ms>
 <div class="ms-sky">{pic("youth-ring", "Seen from above, dozens of young people hold hands in one great ring on the grass", "100vw")}<h2>Youth Ablaze</h2></div>
 <div class="ms-fire"><p class="ms-motto"><span>Faith.</span> <span>Fire.</span> <span>Impact.</span></p>
 <div class="ms-t"><p class="ms-lead">You do not have to wait until you are older for God to use you.</p>
 <p>Youth Ablaze is LCC’s youth ministry. Come with your questions about faith, friendship, school, work and calling, and find people your age who are asking them too. In August 2026 it gave LCC’s teenagers a week of mentorship, a bonfire night and a retreat.</p>
 <p class="ms-do"><a class="ms-ask" href="youth-ablaze.html">Step into Youth Ablaze&nbsp;{GO}</a><a class="ms-link" href="youth-ablaze.html#dynamites">Meet The Dynamites, ages 20 to 30</a></p></div>
 <dl><div><dt>When</dt><dd>Sundays, 1:00 to 2:30 pm</dd></div><div><dt>Where</dt><dd>LCC Youth Chapel, along Kariba Road</dd></div><div><dt>Please note</dt><dd>Time and place are from the November 2026 poster. Check before you travel.</dd></div></dl></div>
</section>

<section class="ms-kids" id="kingdom-kids" data-ms>
 <figure>{pic("kids-stage", "Children in white shirts and gloves lift their hands with their leader on stage", "(max-width:760px) 100vw, 60vw")}</figure>
 <div class="ms-t"><h2 aria-label="Kingdom Kids"><span aria-hidden="true">{kids}</span></h2>
 <p class="ms-lead">Children are the church today, too.</p>
 <p>Kingdom Kids is where our youngest meet Jesus in ways they can hold on to: a story, a song, a dance, a question answered kindly. Their lessons have spoken about real things, such as anger and bitterness, in words a child understands.</p>
 <p>Parents belong here as well. Kingdom Kids has invited families to a Parents’ Sunday, to sit in God’s presence with their children.</p>
 <p class="ms-do"><a class="ms-ask" href="kingdom-kids.html">Explore Kingdom Kids&nbsp;{GO}</a><a class="ms-link" href="kingdom-kids.html#groups">Find your child’s group</a></p></div>
</section>

{momentum_feature.feature()}

<section class="ms-evan" id="evangelism" data-ms>
 <figure class="a">{pic("evan-market", "An LCC member in a blue vest and a market trader smile as they talk beside sacks of vegetables", "(max-width:760px) 92vw, 40vw")}<figcaption>Rongai market, September 2025</figcaption></figure>
 <div class="ms-t"><h2>Evangelism</h2>
 <p class="ms-lead">Somebody told you. Go and tell somebody.</p>
 <p>We take the good news to where people already are: the market stall, the motorbike stage, the football pitch, the roadside. We listen first. Then we speak of Jesus.</p>
 <p>In November 2019 the church went door to door through Freehold, our own neighbourhood. In September 2025 it was Rongai, and 84 people had given their lives to Christ by the second day.</p>
 <p class="ms-do">{ASK("evangelism", "Come out with us")}{YT("t6O3ruY13nc", "Hear “The Call to Evangelism”")}</p></div>
 <figure class="b">{pic("evan-rider", "Two members in yellow vests talk with a man on a motorbike", "(max-width:760px) 46vw, 26vw")}</figure>
 <figure class="c">{pic("evan-street", "Church members sing on the roadside in front of the LCC mobile stage", "(max-width:760px) 46vw, 26vw")}</figure>
</section>

<section class="ms-edm" id="mission-and-discipleship" data-ms>
 <div class="ms-road">{pic("edm-truck", "Missioner One, the LCC mission truck, arrives on a town road at dusk", "100vw")}<h2>Mission and Discipleship <span>(EDM)</span></h2></div>
 <div class="ms-two"><div><h3>Go</h3><p>The church packs its bags. Missioner One, our mission truck, opens into a stage wherever it stops. It has gone out with us to Echariria, and our missions have reached schools and the people of Rongai.</p></div>
 <figure>{pic("edm-hall", "People on wooden benches listen to a preacher in a small hall", "(max-width:760px) 46vw, 24vw")}<figcaption>Echariria mission</figcaption></figure>
 <div><h3>Then stay, and teach</h3><p>A raised hand is a beginning. Discipleship is what follows: baptism, the Bible, prayer and patient friendship, until the one who was taught can teach another.</p></div>
 <figure>{pic("edm-baptism", "Two ministers in white baptise a believer in a blue pool", "(max-width:760px) 46vw, 24vw")}<figcaption>Baptism at LCC, 2026</figcaption></figure></div>
 <p class="ms-do">{ASK("mission-and-discipleship", "Go, or be discipled")}<a class="ms-link" href="loop.html">See how we grow: the Loop</a></p>
</section>

<section class="ms-life"><h2>Life <em>together</em></h2><ul tabindex="0" aria-label="Photographs of ministry life">{moments}</ul></section>

<section class="ms-next"><h2>Coming up</h2>
 <a class="ms-date" href="conference.html"><time datetime="2027-03-30"><b>30</b> March to 4 April 2027</time><span><strong>Cutting Edge Conference</strong>Six days on the theme “Commissioning for the Global Mission”, here at LCC in Nakuru.</span></a>
 <p>Ministry gatherings are announced as they are confirmed. <a href="events.html">See all events</a></p>
</section>

<section class="ms-end">
 <figure>{'<img src="assets/img/come/embrace-1100.webp" srcset="assets/img/come/embrace-640.webp 640w, assets/img/come/embrace-1100.webp 1100w" sizes="(max-width:760px) 92vw, 40vw" width="1100" height="1100" alt="Two women share a warm embrace outside the church" loading="lazy" decoding="async">'}</figure>
 <div><h2>There is a place <em>for you here.</em></h2><p>You do not need to know which ministry yet. Tell us a little about yourself and we will walk with you from there.</p>
 <p class="ms-btns"><a class="btn btn-solid" href="contact.html#message">Help me find my place</a><a class="btn" href="tel:{e(tel['phone_intl'])}">Call {e(tel['phone'])}</a></p>
 <p class="ms-also">Looking for something else? <a href="contact.html#prayer">Ask for prayer</a>, hear <a href="https://www.youtube.com/watch?v=2zIbRK7eDNw" rel="noopener" target="_blank">worship from One Accord Ministers</a>, or see the <a href="event-leaders-summit-2026.html">Leaders’ Summit</a>.</p></div>
</section>
"""
