"""Departments: departments.html, nine department-*.html pages and the registration form they share.

Styles: assets/css/serve.css (class .sv). Behaviour: assets/js/serve.js. Form handling: api/submit.php (type "department").
What is confirmed and what still needs the church: research/departments/REPORT.md.
"""
import html

e = lambda s: html.escape(str(s), quote=True)
D = "assets/img/serve/"
GO = '<span aria-hidden="true">→</span>'

# stem: (widths, width/height of the largest file)
SIZE = {
    "d-ushers": ((700, 1400), 1.45), "d-usher2": ((700, 1280), 1.404), "d-door": ((700, 1500), 1.2), "d-choir": ((700, 1500), 1.388),
    "d-robes": ((800, 1900), 1.547), "d-singer": ((700, 1400), 1.471), "d-protocol": ((700, 1500), 1.409), "d-embrace": ((700, 1500), 1.227),
    "d-carpet": ((700, 1500), 1.266), "d-hall": ((700, 1500), 1.5), "d-media": ((700, 1400), 1.5),
    "d-camera": ((800, 1900), 1.559), "d-truckdesk": ((700, 1400), 1.351), "d-prayer": ((700, 1400), 1.201), "d-prostrate": ((800, 1900), 2.0),
    "d-night": ((800, 1800), 1.84), "d-hands": ((600, 1200), .731), "d-serve": ((700, 1500), 1.531), "d-aprons": ((800, 1800), 1.455),
    "d-tablecups": ((700, 1400), 1.447), "d-flowers": ((700, 1400), 1.267), "d-thanks": ((800, 1900), 1.5), "d-still": ((600, 1200), .793),
    "d-mission": ((700, 1500), 1.295), "d-megaphone": ((800, 1900), 1.5), "d-street": ((700, 1400), 1.5), "d-truck": ((800, 1900), 1.725),
    "o-raise": ((600, 1000), .75), "o-pray": ((800, 1900), 1.614), "o-friends": ((500, 780), 1.193), "o-hands": ((700, 1500), 1.259),
    "o-plates": ((700, 1280), 1.546), "o-cups": ((600, 1000), 1.933), "o-bowed": ((600, 1200), .938), "o-embrace": ((800, 1600), 1.111),
    "d-welcome": ((800, 1600), 1.214), "w-women": ((800, 1800), 1.347), "w-arms": ((700, 1150), .939), "w-table": ((800, 1700), 1.548), "w-one": ((800, 1900), 1.614),
    "g-bus": ((800, 1600), 1.501), "g-crew": ((600, 1200), .74), "g-teens": ((800, 1700), 1.344), "g-deck": ((800, 1800), 1.5), "g-team": ((800, 1500), 1.233),
}


def img(stem, alt, sizes="100vw", cls="", eager=False, pos=""):
    ws, r = SIZE[stem]
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{D}{stem}-{ws[-1]}.webp" srcset="{D}{stem}-{ws[0]}.webp {ws[0]}w, {D}{stem}-{ws[1]}.webp {ws[1]}w" sizes="{sizes}" '
            f'width="{ws[-1]}" height="{round(ws[-1] / r)}" alt="{e(alt)}"{f" style={chr(34)}object-position:{pos}{chr(34)}" if pos else ""}'
            f'{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


# slug, name, sliver photo, focus point, landing line, contribution (landing)
TEAMS = [
    ("ushering", "Ushering", "d-ushers", "76% 50%", "The first hello of a Sunday.", "Welcomes people at the door and helps them find a seat."),
    ("one-accord", "One Accord", "d-choir", "37% 50%", "Many voices, one sound.", "Leads the church in praise and worship."),
    ("protocols", "Protocol", "d-protocol", "20% 50%", "Honour in the details.", "Receives guests and walks with people on their first visit."),
    ("security", "Security", "d-hall", "55% 50%", "So everyone can worship at peace.", "Helps make church a safe and restful place to be."),
    ("media", "Media", "d-media", "42% 50%", "The message goes further than the room.", "Carries sound, pictures and the live stream."),
    ("intercession", "Intercession", "d-prayer", "62% 50%", "Someone has already prayed.", "Stands in prayer for the church and its people."),
    ("hospitality", "Hospitality", "d-serve", "68% 50%", "There is room at the table.", "Serves food and warmth when the church gathers."),
    ("offering", "Offering", "d-flowers", "34% 50%", "Giving is worship, too.", "Serves the moment when the church brings its gifts to God."),
    ("evangelism", "Evangelism", "d-mission", "46% 50%", "Take it to the street.", "Goes out with the good news of Jesus."),
]
NAME = {t[0]: t[1] for t in TEAMS}


def join(slug, text=None, cls="btn btn-clay"):
    """Opens the registration form on the same page. Without JavaScript it leads to the contact page."""
    return f'<a class="{cls}" href="contact.html" data-join="{slug}">{text or "Join " + NAME.get(slug, "a department")}</a>'


def form_dialog(CT):
    opts = "".join(f'<option value="{s}">{e(n)}</option>' for s, n, *_ in TEAMS)
    faces = "".join(f'<img data-face="{t[0]}" src="{D}{t[2]}-700.webp" width="700" height="480" alt="" loading="lazy" decoding="async" style="object-position:{t[3]}" hidden>' for t in TEAMS)
    lines = "".join(f'<p data-line="{t[0]}" hidden>{e(t[4])}</p>' for t in TEAMS)
    return f"""<dialog class="sv-dlg" id="join" aria-labelledby="join-h">
 <button class="sv-x" type="button" data-close aria-label="Close the form"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg></button>
 <div class="sv-dlg-in">
  <div class="sv-dlg-side" aria-hidden="true">{faces}<div>{lines}</div></div>
  <form class="sv-form" action="api/submit.php" method="post" data-serve novalidate>
   <h2 id="join-h" tabindex="-1">Join <span data-team>a department</span></h2>
   <p class="sv-note">Tell us a little about yourself. Fields marked <b class="rq">*</b> are required.</p>
   <input type="hidden" name="type" value="department">
   <div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
   <div class="sv-two">
    {field("j-name", "name", "Full name", req=1, auto="name", mx=100)}
    {field("j-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}
    {field("j-email", "email", "Email", auto="email", typ="email", mx=120)}
    <div class="sv-f"><label for="j-dep">Preferred department <b class="rq">*</b></label><select id="j-dep" name="department" required aria-describedby="j-dep-e"><option value="">Choose one</option>{opts}</select><p class="sv-e" id="j-dep-e"></p></div>
    <div class="sv-f"><label for="j-inv">Your place in LCC now <b class="rq">*</b></label><select id="j-inv" name="involvement" required aria-describedby="j-inv-e"><option value="">Choose one</option><option value="new">I am new here</option><option value="attend">I attend regularly</option><option value="member">I am a member</option><option value="serving">I already serve in a department</option></select><p class="sv-e" id="j-inv-e"></p></div>
    {field("j-when", "availability", "When you can serve", req=1, mx=200, hint="For example: Sunday mornings")}
   </div>
   {field("j-skill", "skills", "Skills or experience that could help", req=1, mx=600, area=2, hint="None yet? Say so. Willing is a good start.")}
   {field("j-why", "why", "Why you would like to join", req=1, mx=800, area=2)}
   {field("j-more", "message", "Anything else we should know", mx=800, area=2)}
   <p class="sv-priv">Your details are kept privately for the church office and the team you choose. If you are under 18, please register with a parent or guardian. <a href="privacy.html">Privacy</a></p>
   <p class="sv-status" role="status" aria-live="polite"></p>
   <button class="btn btn-clay" type="submit"><span>Send my registration</span></button>
  </form>
  <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p><p>Need to talk sooner? Call <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>.</p><button class="btn" type="button" data-close>Back to the page</button></div>
 </div>
</dialog>"""


def field(id_, name, label, req=0, auto="off", typ="text", mx=200, area=0, hint=""):
    r = ' <b class="rq">*</b>' if req else ' <small>optional</small>'
    d = f'{id_}-h {id_}-e' if hint else f"{id_}-e"
    a = f'id="{id_}" name="{name}" maxlength="{mx}" aria-describedby="{d}"{" required" if req else ""} autocomplete="{auto}"'
    box = f'<textarea {a} rows="{max(1, area - 1)}"></textarea>' if area else f'<input type="{typ}" {a}>'
    return f'<div class="sv-f"><label for="{id_}">{label}{r}</label>{f"<p class=sv-h id={id_}-h>{hint}</p>" if hint else ""}{box}<p class="sv-e" id="{id_}-e"></p></div>'


def landing(CT):
    slivers = "".join(f'<li><a href="department-{s}.html">{img(p, "", "(max-width:760px) 20vw, 24vw", eager=i < 5, pos=f)}<span>{e(n)}</span></a></li>' for i, (s, n, p, f, *_) in enumerate(TEAMS))

    def item(i, stem="", alt="", sizes="50vw", pos=""):
        s, n, _, _, line, does = TEAMS[i]
        ph = f'<a class="dp-ph" href="department-{s}.html" tabindex="-1" aria-hidden="true">{img(stem, "", sizes, pos=pos)}</a>' if stem else ""
        return (f'<li class="dp-i dp-{s}" data-in>{ph}<div class="dp-t"><h3><a href="department-{s}.html"><i>{i + 1}</i> {e(n)}</a></h3><p class="dp-l">{e(line)}</p><p>{e(does)}</p>'
                f'<a class="sv-go" href="department-{s}.html">Discover Department<span class="sr-only">: {e(n)}</span> {GO}</a></div></li>')
    return f"""<div class="sv sv-dep">
<section class="dp-hero" aria-labelledby="dp-h">
 <ul class="dp-line" aria-label="The nine departments">{slivers}</ul>
 <div class="dp-say"><h1 id="dp-h">Find your place. <span>Serve with purpose.</span></h1>
  <div><p>Every part of the church has a place in building something greater. Discover the teams serving our church, growing together and making ministry possible.</p>
  <p class="sv-act"><a class="btn btn-clay" href="#teams">Meet the nine teams</a></p></div></div>
</section>
<section class="dp-dir" id="teams" aria-labelledby="dp-d"><h2 id="dp-d" class="dp-dh">Nine departments. <em>One church.</em></h2>
 <ol class="dp-list">
 {item(0, "d-usher2", sizes="(max-width:760px) 100vw, 58vw")}
 {item(1, "d-robes", sizes="(max-width:760px) 100vw, 64vw")}
 {item(2, "d-embrace", sizes="(max-width:760px) 80vw, 34vw", pos="42% 50%")}
 {item(3)}
 {item(4, "d-camera", sizes="(max-width:760px) 100vw, 60vw")}
 {item(5, "d-night", sizes="100vw", pos="30% 50%")}
 {item(6, "d-tablecups", sizes="(max-width:760px) 80vw, 36vw", pos="62% 50%")}
 {item(7, "d-thanks", sizes="(max-width:760px) 100vw, 40vw", pos="60% 50%")}
 {item(8, "d-street", sizes="100vw", pos="60% 40%")}
 </ol>
</section>
<section class="dp-end" aria-labelledby="dp-e"><h2 id="dp-e">Not sure where you fit?</h2><div><p>Pick the team that comes closest and tell us what you enjoy doing. Someone from the church will help you find the right place.</p><p class="sv-act">{join("", "Register to serve")}<a class="sv-go" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
{form_dialog(CT)}
</div>"""


def rail(slug):
    """Way back to the landing page and across to the other eight."""
    links = "".join(f'<a href="department-{s}.html"{" aria-current=page" if s == slug else ""}>{e(n)}</a>' for s, n, *_ in TEAMS)
    return f'<nav class="dq-rail" aria-label="Departments"><a class="dq-all" href="departments.html"><span aria-hidden="true">←</span> All departments</a><div>{links}</div></nav>'


def invite(slug, head, text, cls=""):
    return f'<section class="dq-join {cls}" aria-labelledby="dq-j"><h2 id="dq-j">{head}</h2><div><p>{text}</p><p class="sv-act">{join(slug)}<a class="sv-go" href="departments.html">See the other teams</a></p></div></section>'


def dept_page(slug, CT, C):
    body, inv = PAGES[slug](C)
    return f'<div class="sv sv-one dq-{slug}">\n{body}\n{invite(slug, *inv)}\n{rail(slug)}\n{form_dialog(CT)}\n</div>'


# ------------------------------------------------------------------ the nine
def p_ushering(C):
    steps = [("At the door", "A greeting, and a name if you want to give one."), ("Down the aisle", "A seat for you and whoever came with you."), ("Through the service", "An eye on what people need, so the room can worship.")]
    s = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in steps)
    return f"""<section class="us-hero" aria-labelledby="h"><div class="us-door">{img("d-ushers", "A woman in yellow bends to shake hands with two women at a registration table at LCC", "(max-width:760px) 100vw, 56vw", eager=True, pos="70% 50%")}<i class="us-l"></i><i class="us-r"></i></div>
 <div class="us-t"><p class="dq-k">Ushering</p><h1 id="h">The first <em>hello</em></h1><p class="dq-lead">Before a song is sung or a word is preached, someone has already met you at the door.</p><p class="sv-act">{join("ushering")}</p></div></section>
<section class="us-psalm" data-in><blockquote><p>I had rather be a doorkeeper in the house of my God.</p><cite>Psalm 84:10, KJV</cite></blockquote></section>
<section class="us-walk" aria-labelledby="w" data-in><h2 id="w">From the door to your seat</h2><ol>{s}</ol></section>
<section class="us-why"><figure>{img("d-door", "A guest is greeted with a handshake at the church door while others wait to welcome him", "(max-width:760px) 100vw, 46vw", pos="30% 40%")}</figure>
 <div><h2>Why it matters</h2><p>People decide how a place feels in its first minute. A warm face at the door tells a newcomer that they were expected, and it lets a tired regular breathe out.</p><p>Ushering is a ministry of attention. You notice the mother with full hands, the visitor who has stopped walking, the elder who needs the nearer chair.</p>
 <h2>You may belong here if</h2><p>you like people, you stay kind when it is busy, and you can be cheerful early on a Sunday. No experience is needed. Good ushers learn by standing beside someone who has done it for years: how to read a room, when to step in, and when a nod is enough.</p></div></section>""", ("Will you be someone’s first hello?", "Tell us you are interested and the ushering team can take it from there.")


def p_oneaccord(C):
    vs = {v["id"]: v for v in C["videos"]}
    films = "".join(f'<figure class="video"><div class="frame"><img src="https://i.ytimg.com/vi/{i}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><button class="play" type="button" data-yt="{i}" aria-label="Play video: {e(t)} by One Accord Ministers"></button></div><figcaption>{e(t)}</figcaption></figure>'
                    for i, t in (("20Fv5KWwnww", "Neema Yako"), ("2zIbRK7eDNw", "Adonai"), ("qOhe1RXXToc", "U Mwema")) if i in vs)
    lines = "".join(f'<path d="M0 {20 + i * 40}C 420 {20 + i * 40}, 620 {150 + (i - 3) * 3}, 1440 {150 + (i - 3) * 3}"/>' for i in range(7))
    return f"""<section class="oa-hero" aria-labelledby="h">{img("d-robes", "One Accord singers in purple and white robes lead worship from the red stage at LCC", "100vw", eager=True, pos="50% 35%")}
 <div class="oa-t"><p class="dq-k">One Accord</p><h1 id="h">Many voices.<br>One sound.</h1></div></section>
<section class="oa-say" data-in><svg viewBox="0 0 1440 300" preserveAspectRatio="none" aria-hidden="true">{lines}</svg>
 <div><p class="dq-lead">One Accord Ministers lead praise and worship at Life Celebration Centre. They sing on Sundays, carry the Praise Express services, and record songs the church has come to love.</p>
 <p>“With one accord” is how the book of Acts describes the first believers at prayer (Acts 1:14, KJV). It asks something of a choir: listen to each other before you sing.</p><p class="sv-act">{join("one-accord")}</p></div></section>
<section class="oa-films" aria-labelledby="f"><h2 id="f">Hear them</h2><div>{films}</div></section>
<section class="oa-give"><figure>{img("d-singer", "Three women in white sing into microphones, the nearest with her eyes closed", "(max-width:760px) 100vw, 60vw")}</figure><div><h2>More than Sunday morning</h2><p>What the church hears for twenty minutes begins days earlier: learning parts, praying together, starting the bridge again until it is right.</p><p>There is room for singers and for people who play. Come ready to rehearse, to be corrected kindly, and to point attention away from yourself.</p></div></section>""", ("Bring your voice.", "Tell us what you sing or play, and when you could rehearse.")


def p_protocols(C):
    return f"""<section class="pr-hero" aria-labelledby="h"><p class="dq-k">Protocol</p><h1 id="h">Honour in <em>the details</em></h1><figure>{img("d-carpet", "Women in bright print dresses line a green carpet and clap as guests arrive at LCC", "(max-width:760px) 100vw, 70vw", eager=True, pos="50% 60%")}</figure></section>
<section class="pr-first" aria-labelledby="f" data-in><h2 id="f">If it is your first time</h2>
 <ol><li><b>You are met.</b> Someone from Protocol greets you.</li><li><b>You are walked with.</b> They take you to the guest lounge.</li><li><b>You are looked after.</b> There is something to drink, and time to say hello.</li></ol></section>
<section class="pr-why"><div><h2>Welcoming guests well</h2><p>The Protocol Department receives the people the church has invited and the people who simply came. A visiting preacher and a first-time visitor get the same thing: someone who knew they were coming and knows where they should be.</p>
 <p>Done well, nobody notices the work. They only remember that they were honoured.</p><p class="sv-act">{join("protocols")}</p></div>
 <figure>{img("d-protocol", "A man in a navy suit shakes hands with a guest as two others look on, smiling", "(max-width:760px) 100vw, 44vw")}</figure></section>
<section class="pr-court" aria-labelledby="c" data-in><blockquote><p>In honour preferring one another.</p><cite>Romans 12:10, KJV</cite></blockquote><div><h2 id="c">Small courtesies</h2><ul><li>A name, asked for and pronounced properly.</li><li>A chair that is ready before the guest is.</li><li>An umbrella held a little further over them than over you.</li><li>A thank-you at the gate, when everyone else has gone.</li></ul></div></section>
<section class="pr-self"><h2>It suits people who are</h2><ul><li>Punctual</li><li>Gracious</li><li>Discreet</li><li>Calm when plans change</li></ul></section>""", ("Would you walk with a guest?", "Tell us when you are free and what kind of work you do well.")


def p_security(C):
    return f"""<section class="se-hero" aria-labelledby="h"><p class="dq-k">Security</p><h1 id="h">So everyone can <em>worship at peace</em></h1><figure>{img("d-hall", "The congregation stands together in worship beside the red carpet at LCC", "100vw", eager=True, pos="50% 38%")}</figure></section>
<section class="se-psalm" data-in><blockquote><p>The LORD shall preserve thy going out and thy coming in.</p><cite>Psalm 121:8, KJV</cite></blockquote></section>
<section class="se-why"><h2>A quiet service</h2><div><p>When a mother can close her eyes in prayer, when a grandfather finds his way out without hurry, when the only thing anyone remembers is the worship, this team has done its work.</p><p>They serve with patience and courtesy. They are there for the church family and for every visitor who walks in.</p><p class="sv-act">{join("security")}</p></div></section>
<section class="se-day" aria-labelledby="d" data-in><h2 id="d">What looking after people looks like</h2><ul><li><h3>Noticing</h3><p>Someone unsteady on the step. A visitor turning in circles. A worried face at the back.</p></li><li><h3>Helping</h3><p>A steady arm, a clear direction, a glass of water. Most of this work is plain kindness.</p></li><li><h3>Staying calm</h3><p>When something goes wrong, people look for a quiet voice. This team learns to be one.</p></li></ul></section>
<section class="se-self"><ul><li><b>Calm</b><span>when others are not</span></li><li><b>Courteous</b><span>to everyone, every time</span></li><li><b>Trustworthy</b><span>with what you see and hear</span></li></ul><p>How the team works is kept within the team. That is part of looking after people.</p></section>""", ("Could you be a steady presence?", "Send your details and someone from the church will speak with you in person.")


def p_media(C):
    return f"""<section class="me-hero" aria-labelledby="h"><div class="me-view">{img("d-media", "A media team member at a sound desk and laptop, lit by a blue stage light", "100vw", eager=True, pos="50% 30%")}<i></i><i></i><i></i><i></i></div>
 <div class="me-t"><p class="dq-k">Media</p><h1 id="h">The message goes further than the room</h1></div></section>
<section class="me-far" data-in><p class="dq-lead">Both Sunday services stream live on YouTube. Someone in another town, or at home with a sick child, hears the same word at the same moment because this team is at its post.</p><p class="sv-act">{join("media")}<a class="sv-go" href="https://live.lcc.germaineinstitute.ac.ke/">See their work on Sunday {GO}</a></p></section>
<section class="me-reel" aria-labelledby="r"><h2 id="r">Where the team works</h2>
 <div class="me-track"><figure>{img("d-camera", "A camera operator films a full church from the back of the hall", "(max-width:760px) 82vw, 52vw", pos="20% 60%")}<figcaption><b>Camera</b> Finding the face that tells the story.</figcaption></figure>
 <figure>{img("d-truckdesk", "A man works at a sound desk inside the church’s mobile stage", "(max-width:760px) 82vw, 34vw")}<figcaption><b>Sound</b> In the hall, and out on the road.</figcaption></figure>
 <div class="me-text"><p><b>Live stream</b> Every Sunday, both services.</p><p><b>Photographs</b> The moments the church looks back on.</p></div></div></section>
<section class="me-crew" aria-labelledby="cr" data-in><h2 id="cr">Every screen has people behind it</h2><ol><li><b>Words on the screen</b><span>The next line of the song, a breath before it is sung.</span></li><li><b>The picture</b><span>Where to look, and when to look away.</span></li><li><b>The mix</b><span>A voice that can be heard without anyone thinking about the sound.</span></li><li><b>The edit</b><span>One sentence from Sunday that somebody needs on Wednesday.</span></li></ol></section>
<section class="me-why"><h2>Skill, given as an offering</h2><div><p>In December 2026 the church invited people trained in media to bring what they know and serve with it. If you have the training, there is a place to use it. If you are still learning, say so. You will need patience, an early start and the humility to go unseen.</p></div></section>""", ("Will you help it travel?", "Tell us what you have worked with, or what you would like to learn.")


def p_intercession(C):
    return f"""<section class="in-hero" aria-labelledby="h">{img("d-night", "People pray with open hands in the dark at a night of prayer", "100vw", eager=True, pos="26% 40%")}<div><p class="dq-k">Intercession</p><h1 id="h">Someone has already prayed</h1></div></section>
<section class="in-still" data-in><p>Before the doors open.</p><p>Before the first song.</p><p>Before you knew what to ask for.</p></section>
<section class="in-why"><div><p class="dq-lead">To intercede is to stand in prayer on behalf of someone else.</p><p>LCC’s intercessors pray for the church, its leaders, its families and its city. In April 2026 the church thanked them publicly for having “stood in the gap continually day and night.”</p></div>
 <figure>{img("d-prostrate", "A man lies face down in prayer on the red carpet", "(max-width:760px) 100vw, 62vw", pos="60% 50%")}</figure></section>
<section class="in-how" aria-labelledby="hw" data-in><h2 id="hw">How to carry someone in prayer</h2><ol><li><b>Listen first.</b> To them, and to God.</li><li><b>Say their name.</b> Prayer for “everyone” is easily forgotten.</li><li><b>Stay with it.</b> Some doors open on the first knock. Many do not.</li><li><b>Keep it safe.</b> What is shared for prayer is not shared for conversation.</li></ol></section>
<section class="in-when"><h2>Prayer in the life of LCC</h2><p>Intercessors join the church in its nights of prayer, called <a href="prayer-kesha.html">Kesha</a>, including the Crossover on 31 December. The church also prays every week: on Monday at 6:20 am, for <a href="prayer-fallow-ground.html">Breaking the Fallow Ground</a>, and on Friday from 5:15 pm, for <a href="prayer-ruach-elohim.html">Ruach Elohim</a>. Changes are announced on <a href="https://www.facebook.com/LifeCelebrationCentre" rel="noopener" target="_blank">Facebook</a>.</p>
 <p class="sv-act">{join("intercession")}<a class="sv-go" href="contact.html#prayer">Ask someone to pray for you {GO}</a></p></section>""", ("Will you keep watch?", "You do not need fine words. You need to be willing to stay.", "in-join")


def p_hospitality(C):
    return f"""<section class="ho-hero" aria-labelledby="h"><div class="ho-plate">{img("d-aprons", "Three people talk behind a table laid with food trays in the church courtyard", "(max-width:760px) 90vw, 56vw", eager=True, pos="54% 40%")}</div>
 <div class="ho-t"><p class="dq-k">Hospitality</p><h1 id="h">There is room at <em>the table</em></h1><p class="dq-lead">Some people meet the love of God in a sermon. Others meet it in a hot plate and someone who asks how they are.</p><p class="sv-act">{join("hospitality")}</p></div></section>
<section class="ho-set" aria-labelledby="s" data-in><h2 id="s">Laying the table</h2><ul><li><b>Set</b> Tables, cups and plates, before anyone thinks of being hungry.</li><li><b>Serve</b> Food and drink at church gatherings, handed over with a smile.</li><li><b>Sit</b> A place beside the person who came alone.</li></ul></section>
<section class="ho-why"><figure>{img("d-serve", "Women serve rice and bananas to a line of guests inside the church hall", "(max-width:760px) 100vw, 62vw", pos="60% 60%")}</figure><div><h2>Serving that people can taste</h2><p>Conferences, fellowships and time together after a service all need hands. This team makes a crowd feel like a household.</p><p>If you cook, carry, wash up, decorate or simply cannot bear to see someone standing alone, you already understand the work.</p></div></section>
<section class="ho-jobs" aria-labelledby="jb" data-in><h2 id="jb">A job for every kind of hand</h2><p class="ho-big">Peel, stir, <em>pour,</em> carry, <em>serve,</em> wipe, wash, <em>stack</em> and sit down with someone.</p><blockquote><p>Be not forgetful to entertain strangers: for thereby some have entertained angels unawares.</p><cite>Hebrews 13:2, KJV</cite></blockquote></section>""", ("Pull up a chair, or carry one.", "Tell us what you enjoy doing and which days suit you.")


def p_offering(C):
    return f"""<section class="of-hero" aria-labelledby="h"><div><p class="dq-k">Offering</p><h1 id="h">Giving is <em>worship, too</em></h1><p class="dq-lead">There is a moment in the service when the whole church brings something to God. This team serves that moment.</p><p class="sv-act">{join("offering")}</p></div>
 <figure>{img("d-flowers", "A man hands a bunch of roses to a woman during a service at LCC", "(max-width:760px) 100vw, 46vw", eager=True, pos="50% 50%")}</figure></section>
<section class="of-verse" data-in><blockquote><p>God loveth a cheerful giver.</p><cite>2 Corinthians 9:7, KJV</cite></blockquote></section>
<section class="of-coins" aria-labelledby="co" data-in><svg viewBox="0 0 420 260" aria-hidden="true"><g class="c1"><circle cx="140" cy="130" r="92"/><circle cx="140" cy="130" r="74"/><path d="M140 84v92M112 112h56"/></g><g class="c2"><circle cx="292" cy="150" r="78"/><circle cx="292" cy="150" r="62"/><path d="M292 112v76M269 135h46"/></g></svg><div><h2 id="co">Two small coins</h2><p>Jesus once sat and watched people give. The rich put in a great deal. Then a widow came with two of the smallest coins there were, and he called his disciples over to look at her (Mark 12:41–44).</p><p>He was not counting. He was reading hearts. Everyone who serves at the offering stands close to that story, week after week.</p></div></section>
<section class="of-why"><figure>{img("d-still", "A young woman in yellow stands in worship with her eyes closed and her hands together", "(max-width:760px) 70vw, 30vw")}</figure><div><h2>Reverence and order</h2><p>A gift may be large or it may be all that someone had. Either way it is given to God, and it deserves to be received with respect.</p><p>The offering team helps the church give without hurry or distraction, so the attention stays where it belongs.</p>
 <ul><li>Integrity</li><li>Reverence</li><li>Faithfulness</li></ul></div></section>
<section class="of-trust" aria-labelledby="tr" data-in><h2 id="tr">Trust is the real work</h2><div><p class="dq-lead">Stewardship means looking after something that belongs to someone else.</p><p>What the church gives belongs to God, and it was hard-earned by the people who gave it. So this ministry asks for honest hands, a quiet tongue and the kind of care that holds when nobody is watching. Accountability is not suspicion. It is how we protect one another, and the good name of the church.</p>
 <h3>You may belong here if</h3><p>you are dependable, you are careful with details, and you can keep a confidence. You do not need to be an accountant. You need to be trusted, and to want to stay that way.</p><p class="dq-small">Would you like to give? Everything you need is on the <a href="give.html">Give page</a>.</p></div></section>""", ("Could you serve this moment?", "Send your details and the church will talk with you about what serving here involves.")


def p_evangelism(C):
    return f"""<section class="ev-hero" aria-labelledby="h">{img("d-megaphone", "A man in a blue vest raises his hand and speaks through a megaphone from the church’s mobile stage", "100vw", eager=True, pos="50% 40%")}<div><p class="dq-k">Evangelism</p><h1 id="h">Take it to the street</h1></div></section>
<section class="ev-road" data-in><p class="dq-lead">The gospel was never meant to stay indoors. This team goes to the market, the bus stage and the open field, and starts conversations about Jesus.</p><p class="sv-act">{join("evangelism")}<a class="sv-go" href="ministries.html#evangelism">Evangelism in LCC’s ministries {GO}</a></p></section>
<section class="ev-rongai" aria-labelledby="g"><figure>{img("d-mission", "Mission workers in bright vests gather in a circle as a leader points the way", "(max-width:760px) 100vw, 56vw")}</figure><div><h2 id="g">Six days in Rongai</h2><p>From 9 to 14 September 2025, LCC joined the “Rongai for Jesus” mission. Teams in bright vests spoke with traders and riders, prayed with people where they stood, and preached from a stage on wheels.</p></div></section>
<section class="ev-talk" aria-labelledby="tk" data-in><h2 id="tk">How it starts</h2><ol><li><b>“Habari?”</b><span>Greet the person, not the target.</span></li><li><b>“How is business today?”</b><span>Then listen to the whole answer.</span></li><li><b>“Can I tell you what happened to me?”</b><span>Your own story is the one nobody can argue with.</span></li><li><b>“May I pray with you?”</b><span>A no is fine. You were kind, and they will remember it.</span></li></ol></section>
<section class="ev-truck"><figure>{img("d-truck", "Young people dance and sing beside the church’s mobile stage", "100vw", pos="50% 60%")}</figure><div><h2>A stage that drives</h2><p>The church’s mobile stage turns a roadside into a place of worship. Around it there is work for every temperament: some preach, some sing, some hand out a flyer and listen.</p></div></section>""", ("Your street is waiting.", "No speech needed. Tell us you are willing to go.")


PAGES = {"ushering": p_ushering, "one-accord": p_oneaccord, "protocols": p_protocols, "security": p_security, "media": p_media,
         "intercession": p_intercession, "hospitality": p_hospitality, "offering": p_offering, "evangelism": p_evangelism}
DESC = {
    "ushering": "The ushering team at LCC Nakuru welcomes people at the door and helps them find a seat. See what the team does and register to join.",
    "one-accord": "One Accord Ministers lead praise and worship at LCC Nakuru. Hear the team and register to join.",
    "protocols": "The Protocol Department at LCC Nakuru receives guests and walks with first-time visitors. Register to join.",
    "security": "The security team helps make LCC Nakuru a calm, safe place to worship. Register your interest in serving.",
    "media": "The media team at LCC Nakuru carries sound, pictures and the Sunday live stream. Register to join.",
    "intercession": "LCC Nakuru’s intercessors stand in prayer for the church and its people. Register to join.",
    "hospitality": "The hospitality team at LCC Nakuru serves food and warmth when the church gathers. Register to join.",
    "offering": "The offering team at LCC Nakuru serves the moment when the church brings its gifts to God. Register to join.",
    "evangelism": "The evangelism team at LCC Nakuru takes the good news of Jesus to markets, streets and missions. Register to join.",
}


def pages(C):
    CT = C["contact"]
    out = [("departments.html", "Departments", "Find your place and serve with purpose. Meet the nine departments serving Life Celebration Centre (LCC) Nakuru and register to join one.", landing(CT))]
    for s, n, *_ in TEAMS:
        out.append((f"department-{s}.html", n, DESC[s], dept_page(s, CT, C)))
    return out
