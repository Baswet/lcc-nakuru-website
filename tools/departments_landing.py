"""Departments (departments.html): find a team by what you enjoy, then meet all eight in the order a Sunday needs them.
Styles: assets/css/departments.css. Behaviour: assets/js/departments.js. The registration form and the single pages: tools/departments_page.py.
Facts and photographs: research/departments/REPORT.md. No photograph of the Security team is published: that picture shows the congregation and says so."""
import html

e = lambda s: html.escape(str(s), quote=True)
CSS = '\n<link rel="stylesheet" href="assets/css/departments.css">'
JS = '\n<script src="assets/js/departments.js" defer></script>'
GO = '<span aria-hidden="true">→</span>'
D = "assets/img/serve/"

# address, name, "I would love to ...", what the team does, finder photo, focus, what the photo shows
EIGHT = [
    ("ushering", "Ushering", "welcome people", "Ushers meet you at the door, help you find a seat, and keep an eye on what people need so the room can worship.", "d-ushers", "70% 50%", "A woman shakes hands with two women at a table by the door"),
    ("one-accord", "One Accord Ministers", "sing and play", "One Accord Ministers lead praise and worship, carry the Praise Express services and record songs the church has come to love.", "d-choir", "46% 50%", "Singers in white and red on the LCC stage"),
    ("protocols", "Protocol", "look after guests", "Protocol receives invited guests and first-time visitors alike, walks with them, and makes sure they feel at home.", "d-door", "44% 50%", "Two men greet each other with a handshake at the church door"),
    ("security", "Security", "keep people safe", "This team serves with patience and courtesy, so that everyone who walks in can worship at peace.", "d-hall", "56% 50%", "The congregation at worship: the people this team looks after"),
    ("media", "Media", "work with cameras and sound", "Media carries the sound, the pictures, the words on the screen and the live stream every Sunday.", "d-media", "42% 50%", "A man works at a sound desk"),
    ("intercession", "Intercession", "pray for others", "Intercessors stand in prayer for the church, its leaders, its families and its city.", "d-prayer", "62% 50%", "A woman prays with open hands"),
    ("hospitality", "Hospitality", "cook, serve and share a table", "Hospitality serves food and drink when the church gathers, and finds a seat beside the person who came alone.", "w-table", "50% 50%", "Members share a meal around a long table"),
    ("offering", "Offering", "serve with quiet reverence", "This team serves the moment in the service when the whole church brings its gifts to God.", "d-flowers", "40% 50%", "A man hands flowers to a woman in church"),
]
NAME = {d[0]: d[1] for d in EIGHT}


def render(CT, img, join, dialog):
    tabs = "".join(f'<li role="presentation"><button type="button" role="tab" id="ft-{s}" aria-controls="fp-{s}" aria-selected="{"false" if i else "true"}"{" tabindex=-1" if i else ""}><span>{e(love)}</span><small>{e(n)}</small></button></li>' for i, (s, n, love, *_) in enumerate(EIGHT))
    panes = "".join(f'<div role="tabpanel" id="fp-{s}" aria-labelledby="ft-{s}" class="dn-pane"><figure>{img(ph, alt, "(max-width:760px) 100vw, 44vw", pos=pos)}</figure><div><h3>{e(n)}</h3><p>{e(does)}</p>'
                    f'<p class="sv-act">{join(s, "I want to join", "btn btn-clay")}<a class="sv-go" href="department-{s}.html">Discover {e(n)} {GO}</a></p></div></div>' for s, n, _, does, ph, pos, alt in EIGHT)

    def meet(s, when, line, ph, alt, pos="", sizes="100vw", cap="", cls=""):
        return (f'<article class="dn-m dn-{s} {cls}" data-in><figure><a href="department-{s}.html" tabindex="-1" aria-hidden="true">{img(ph, "", sizes, pos=pos)}</a>{f"<figcaption>{e(cap)}</figcaption>" if cap else ""}</figure>'
                f'<div class="dn-t"><p class="dn-w">{e(when)}</p><h3><a href="department-{s}.html">{e(NAME[s])}</a></h3><p>{e(line)}</p><a class="sv-go" href="department-{s}.html">Discover {e(NAME[s])} {GO}</a></div></article>')
    story = (meet("intercession", "Before the doors open", "Someone has already prayed for you, and for the whole church.", "d-prostrate", "", "50% 60%")
             + '<div class="dn-two">' + meet("security", "At the gate", "A calm face and a steady arm, so everyone can worship at peace.", "d-hall", "", "62% 50%", "(max-width:760px) 60vw, 30vw", "The congregation they look after")
             + meet("ushering", "At the door", "The first hello of your Sunday, and a seat for whoever came with you.", "d-usher2", "", "50% 50%", "(max-width:760px) 100vw, 62vw") + "</div>"
             + meet("protocols", "When a guest arrives", "A visiting preacher and a first-time visitor are met with the same honour.", "d-protocol", "", "40% 40%", "(max-width:760px) 100vw, 58vw")
             + meet("one-accord", "The first song", "Many voices, one sound. The church sings because they rehearsed.", "d-robes", "", "50% 34%")
             + '<div class="dn-pair">' + meet("offering", "When we give", "Giving is worship, too, and it is received with respect.", "d-still", "", "50% 20%", "(max-width:760px) 100vw, 40vw")
             + meet("media", "For everyone who could not come", "The message goes further than the room.", "d-camera", "", "40% 50%", "(max-width:760px) 100vw, 60vw") + "</div>"
             + meet("hospitality", "And afterwards", "There is room at the table, and something hot on the plate.", "d-serve", "", "60% 50%", "(max-width:760px) 100vw, 66vw"))
    wall = [f'<li><a href="department-{s}.html">{img(ph, "", "(max-width:760px) 33vw, 12vw", pos=pos)}<span>{e(n.replace(" Ministers", ""))}</span></a></li>' for s, n, _, _, ph, pos, _ in EIGHT]
    wall.insert(5, f'<li class="dn-you">{join("", "<b>You</b><span>Your place</span>", "dn-seat")}</li>')
    return f"""<div class="sv sv-dep dn">
<section class="dn-hero" aria-labelledby="dn-h"><figure>{img("d-aprons", "Three church members talk across a serving table in the LCC courtyard", "(max-width:760px) 100vw, 80vw", eager=True, pos="50% 30%")}</figure>
 <div class="dn-say"><h1 id="dn-h"><span>Find Your</span> <span>Place to</span> <em>Serve</em></h1><div><p>Every Sunday at LCC is carried by people who gave what they had: a song, a seat, a prayer, a plate of food. There is room for what you bring, too.</p>
 <p class="sv-act"><a class="btn btn-sun" href="#departments">Explore Our Departments</a>{join("", "I Want to Serve", "btn btn-ghost-light")}</p></div></div></section>
<section class="dn-heart" aria-labelledby="dn-v"><blockquote data-in><p id="dn-v">As every man hath received the gift, <em>even so minister</em> the same one to another.</p><cite>1 Peter 4:10, KJV</cite></blockquote>
 <div class="dn-lead"><img src="assets/img/leaders/eric-haga-530.webp" srcset="assets/img/leaders/eric-haga-300.webp 300w, assets/img/leaders/eric-haga-530.webp 530w" sizes="200px" width="530" height="530" alt="Rev. Eric Haga" loading="lazy" decoding="async"><p><b>Led by Rev. Eric Haga, Associate Pastor.</b> These teams make a Sunday possible, and there is room in every one of them.</p></div></section>
<section class="dn-find" id="departments" aria-labelledby="dn-f" data-dn><h2 id="dn-f">I would love to…</h2><ul class="dn-tabs" role="tablist" aria-label="What you enjoy" aria-orientation="vertical">{tabs}</ul><div class="dn-stage">{panes}</div></section>
<section class="dn-story" aria-labelledby="dn-s"><header><h2 id="dn-s">One Sunday. <em>Eight teams.</em></h2><p>Meet them in the order a Sunday needs them.</p></header>{story}</section>
<section class="dn-end" id="serve" aria-labelledby="dn-e"><div class="dn-end-t"><h2 id="dn-e">Your Place <em>Is Here.</em></h2><div><p>Whether you enjoy welcoming people, serving behind the scenes, leading in worship or praying for others, there is room for you. Not sure where you fit? Tell us what you enjoy and we will help you find it.</p><p class="sv-act">{join("", "I Want to Serve", "btn btn-sun")}<a class="sv-go" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></div>
 <ul class="dn-wall">{"".join(wall)}</ul><p class="dn-ev">Drawn to the streets and the markets? <a href="department-evangelism.html">Evangelism has a team too</a>.</p></section>
{dialog}
</div>"""
