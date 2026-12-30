"""The site header's menu: main links, the four open panels (About, Ministries, Events, More) and the phone menu.
One list of links serves every screen. Styles: assets/css/nav.css. Behaviour: assets/js/nav.js. Record: research/navigation/RECORD.md.
To add a page, add one line to PANELS. Each destination appears once."""

# "Evangelism & Mission" is the short menu label for Evangelism, Mission and Discipleship (EDM), as on the Ministries page.
G = "assets/img/"
# (address, name, one plain line, photograph, focus)
PANELS = {
    "about": ("about.html", "About", "arch", "Our story", [
        ("leadership.html", "Leadership", "The pastors who shepherd and teach the LCC family.", "leaders/elijah-mary-portrait-894", "50% 20%"),
        ("loop.html", "The Loop", "Encounter God, grow, serve and go out for others.", "loop-journey/courtyard-700", "50% 50%"),
        ("news.html", "News &amp; gallery", "Photographs and stories from church life.", "serve/d-camera-800", "50% 50%"),
    ]),
    "ministries": ("ministries.html", "Ministries", "quarter", "All ministries", [
        ("ministries.html#eagles", "Eagles", "The men of the church, learning to wait on God and rise.", "six/eagles-two-760", "60% 30%"),
        ("ministries.html#daughters-of-faith", "Daughters of Faith", "Women who pray for one another by name.", "six/women-six-760", "50% 40%"),
        ("youth-ablaze.html", "Youth Ablaze", "Every Sunday, 1:00 pm to 2:30 pm, for young people.", "six/youth-dance-760", "50% 40%"),
        ("kingdom-kids.html", "Kingdom Kids", "Where our youngest meet Jesus through story and song.", "six/kids-stage-760", "50% 40%"),
        ("ministries.html#evangelism", "Evangelism &amp; Mission", "Taking the good news out, then staying to teach.", "six/edm-truck-800", "40% 50%"),
        ("momentum.html", "Momentum", "Friendship, Scripture and prayer for unmarried adults aged 31 and above.", "momentum/friends-900", "35% 40%"),
    ]),
    "events": ("events.html", "Events", "sail", "Coming up", [
        ("conference.html", "Cutting Edge 2027", "30 March to 4 April, here in Nakuru.", "events/conference-hall-900", "50% 50%"),
        ("events.html#calendar", "The year ahead", "National gatherings and LCC’s own dates for 2027.", "serve/d-hall-700", "50% 50%"),
        ("services.html", "Service times", "Sundays, and a place to pray most days of the week.", "serve/d-ushers-700", "50% 30%"),
        ("events.html#archive", "Past events", "Conferences, services and nights of prayer to look back on.", "serve/d-night-800", "15% 50%"),
    ]),
    "more": (None, "More", "circle", None, [
        ("departments.html", "Departments", "The teams that make a Sunday possible, with room for you.", "serve/d-choir-700", "58% 50%"),
        ("testimonies.html", "Prayers &amp; Testimonies", "Ask for prayer, join us in prayer, or share what God has done.", "pray/bowed-800", "70% 40%"),
        ("daily-devotion.html", "Daily Devotion", "A passage, a reflection and a prayer to begin your day.", "loop-journey/notes-700", "35% 50%"),
        ("home-churches.html", "Home Churches", "A few people, one living room, an open Bible.", "serve/o-embrace-800", "50% 40%"),
        ("community-outreach.html", "Community Outreach", "Four ways the church leaves the building.", "serve/d-welcome-800", "90% 40%"),
        ("we-care.html", "We-Care", "Church members standing with each other in hard seasons.", "serve/w-table-800", "50% 50%"),
        ("kings-crest-academy.html", "King’s Crest Academy", "Our school, part of the ministry God has entrusted to us.", "kings/bus-855", "40% 50%"),
        ("truth-tv.html", "Truth TV", "Gospel programmes made in Nakuru, to watch any time.", "serve/g-crew-600", "50% 25%"),
        ("rites-of-passage.html", "Rites of Passage", "Walking with boys as they grow into men of faith.", "serve/o-hands-700", "50% 50%"),
        ("books-and-publications.html", "Books &amp; Publications", "Eight books by Rev. Elijah Mwangi, and how to get them.", "books/discipleship-manual-760", "50% 45%"),
    ]),
}
ORDER = [("./", "Home"), "about", "ministries", ("sermons.html", "Sermons"), "events", ("give.html", "Give"), ("contact.html", "Contact"), "more"]
BOOK = '<svg class="nv-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.500C10 5 6.500 4.500 3.500 5v13.500c3-.5 6.500 0 8.500 1.500 2-1.500 5.500-2 8.500-1.500V5c-3-.5-6.500 0-8.500 1.500zM12 6.500V20"/></svg>'
ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'


def build(slug, current, watch, phone_intl, phone, email):
    here = lambda h: ' aria-current="page"' if h.split("#")[0] == slug and "#" not in h else ""
    out = ""
    for item in ORDER:
        if isinstance(item, tuple):
            h, t = item
            on = ' aria-current="page"' if h == slug or (h == "./" and slug == "index.html") else ""
            out += f'<li class="nv-i{" nv-home" if h == "./" else ""}"><a class="nv-a" href="{h}"{on}>{t}</a></li>'
            continue
        href, name, shape, first, links = PANELS[item]
        inside = any(h.split("#")[0] == slug and h.split("#")[0] != href for h, *_ in links) or (slug not in (href, "index.html") and current == href)
        on = here(href) if href else ""
        top = (f'<a class="nv-a" href="{href}"{on}>{name}</a><button class="nv-b" type="button" aria-expanded="false" aria-controls="nv-{item}"><span class="sr-only">{name} menu</span></button>' if href else
               f'<button class="nv-a nv-b" type="button" aria-expanded="false" aria-controls="nv-{item}">{name}</button>')
        lis = f'<li class="nv-first"><a href="{href}"{on}>{first}</a></li>' if first else ""
        lis += "".join(f'<li><a href="{h}"{here(h)} data-pic="{G}{p}.webp" data-pos="{pos}">{BOOK if h == "daily-devotion.html" else ""}{t}<small>{d}</small></a></li>' for h, t, d, p, pos in links)
        out += (f'<li class="nv-i nv-has{" is-in" if inside else ""}">{top}<div class="nv-p" id="nv-{item}"><button class="nv-back" type="button">{ARROW}Menu</button>'
                f'<p class="nv-h" aria-hidden="true">{name}</p><ul class="nv-l n{len(links)}">{lis}</ul></div></li>')
    return (f'<div class="nv-stage" aria-hidden="true"><i class="nv-ring"></i><div class="nv-win"></div></div>'
            f'<ul class="nv-t">{out}</ul>'
            f'<p class="nv-dock"><a class="nv-watch" href="{watch}">Watch Live</a><a class="nv-visit" href="visit.html"{here("visit.html")}>Plan your visit</a></p>'
            f'<p class="nv-foot"><a href="tel:{phone_intl}">{phone}</a><a href="mailto:{email}">{email}</a></p>')
