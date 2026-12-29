"""Community Outreach: community-outreach.html and its areas (the fourth, rehabilitation, is in more_pages.py), plus home-churches.html.

Guiding line: Love God. Love People. Forms go to api/submit.php (types "outreach" and "store").
Confirmed, researched and proposed wording is listed in research/community-outreach/REPORT.md.
"""
import html
import prayer_page
import support
import upgrade_pages
from departments_page import img, field, GO

e = lambda s: html.escape(str(s), quote=True)
AREAS = [("care", "Care Ministry"), ("store", "The Tabitha and Cornelius Store"), ("destiny", "Child of Destiny"), ("thursday", "Rehabilitation programme"), ("any", "Wherever I am needed")]


def offer(area, text, cls="btn btn-clay"):
    return f'<a class="{cls}" href="contact.html" data-area="{area}">{text}</a>'


def offer_dialog(CT):
    opts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in AREAS)
    return f"""<dialog class="sv-dlg sv-dlg-one" id="offer" aria-labelledby="offer-h">
 <button class="sv-x" type="button" data-close aria-label="Close the form"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg></button>
 <div class="sv-dlg-in"><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate>
   <h2 id="offer-h" tabindex="-1">Offer to help</h2>
   <p class="sv-note">For people who would like to serve. Fields marked <b class="rq">*</b> are required.</p>
   <input type="hidden" name="type" value="outreach"><div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
   <div class="sv-two">{field("o-name", "name", "Full name", req=1, auto="name", mx=100)}{field("o-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("o-email", "email", "Email", auto="email", typ="email", mx=120)}
   <div class="sv-f"><label for="o-area">Where you would like to help <b class="rq">*</b></label><select id="o-area" name="area" required aria-describedby="o-area-e"><option value="">Choose one</option>{opts}</select><p class="sv-e" id="o-area-e"></p></div></div>
   {field("o-skill", "skills", "Skills or experience", mx=600, area=2)}
   {field("o-msg", "message", "A short message", req=1, mx=800, area=3, hint="Please leave out private details about anyone’s health, family or money.")}
   <p class="sv-priv">Kept privately for the church office. If you are under 18, please ask a parent or guardian to write to us. <a href="privacy.html">Privacy</a></p>
   <p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>Send my offer</span></button>
  </form><div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p><button class="btn" type="button" data-close>Back to the page</button></div></div>
</dialog>"""


def back(here):
    links = [("care-ministry.html", "Care Ministry"), ("tabitha-cornelius-store.html", "The Store"), ("child-of-destiny.html", "Child of Destiny"), ("rehabilitation-programme.html", "Rehabilitation programme")]
    return ('<nav class="dq-rail" aria-label="Community Outreach"><a class="dq-all" href="community-outreach.html"><span aria-hidden="true">←</span> Community Outreach</a><div>'
            + "".join(f'<a href="{h}"{" aria-current=page" if h == here else ""}>{t}</a>' for h, t in links) + "</div></nav>")


def cloth(x, base, w, items):
    """A stack of folded cloth standing on a shelf. items: fills from the bottom up."""
    out, y = "", base
    for i, f in enumerate(items):
        dx = (i % 3 - 1) * 4
        y -= 25
        out += f'<path d="M{x + dx + 9} {y}H{x + dx + w - 4}q8 0 8 12t-8 12H{x + dx + 9}q-10 0-10-12t10-12Z" fill="{f}"/><path d="M{x + dx + 7} {y + 12}H{x + dx + w - 16}" stroke="#060555" stroke-opacity=".28" stroke-width="1.6"/>'
    return out


def house(cls="", k="a"):
    """The Store drawn as a house of shelves. An illustration: LCC has not published a photograph of the Store."""
    p = lambda n: f"url(#{k}{n})"
    return f"""<svg class="hs {cls}" viewBox="0 0 640 760" aria-hidden="true" focusable="false"><defs>
 <pattern id="{k}1" width="26" height="26" patternUnits="userSpaceOnUse"><rect width="26" height="26" fill="#EE283B"/><path d="M0 13 13 0l13 13-13 13Z" fill="#F5F7FA"/><circle cx="13" cy="13" r="4" fill="#24338A"/></pattern>
 <pattern id="{k}2" width="18" height="18" patternUnits="userSpaceOnUse"><rect width="18" height="18" fill="#AEBBF2"/><circle cx="9" cy="9" r="4" fill="#24338A"/></pattern>
 <pattern id="{k}3" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="16" height="16" fill="#F5F7FA"/><rect width="8" height="16" fill="#CC1B2D"/></pattern>
 <pattern id="{k}4" width="34" height="24" patternUnits="userSpaceOnUse"><rect width="34" height="24" fill="#3A4BB0"/><path d="M0 24 17 0l17 24" fill="none" stroke="#F5F7FA" stroke-width="4"/></pattern></defs>
 <path d="M20 292 320 24l300 268v452H20Z" fill="#060555"/><path d="M56 306 320 70l264 236v402H56Z" fill="#18246B"/>
 <g class="hs-a"><path d="M150 262H490" stroke="#CDD7E1" stroke-width="6" stroke-linecap="round"/>
  <path d="M238 262v14M320 262v14M402 262v14" stroke="#CDD7E1" stroke-width="4"/>
  <path d="m214 288 24-12 24 12 22 22-15 15-9-8v74h-44v-74l-9 8-15-15Z" fill="{p(2)}"/><path d="m300 284 20-8 20 8-5 34 27 82h-84l27-82Z" fill="{p(1)}"/><path d="m378 288 24-12 24 12 22 22-15 15-9-8v74h-44v-74l-9 8-15-15Z" fill="#F5F7FA"/></g>
 <path d="M56 436H584M56 572H584" stroke="#CDD7E1" stroke-width="10"/>
 <g class="hs-b">{cloth(92, 431, 0, [])}{cloth(84, 567, 132, [p(4), "#F5F7FA", p(1), "#AEBBF2"])}{cloth(244, 567, 120, ["#EE283B", p(2), "#CDD7E1"])}
  <path d="M414 567c-12-66-8-92 4-98 26-10 62-10 88 0 12 6 16 32 4 98Z" fill="#E6EBF2"/><path d="M420 470c26 10 58 10 84 0" fill="none" stroke="#24338A" stroke-width="4" stroke-dasharray="8 6"/><path d="M462 500v44M462 512c-14-2-16-12-16-12 12 0 16 6 16 12Zm0 14c14-2 16-12 16-12-12 0-16 6-16 12Z" fill="#24338A" stroke="#24338A" stroke-width="3"/></g>
 <g class="hs-c"><path d="M88 636h150l-16 70H104Z" fill="#C98B4E"/><path d="M88 636h150M94 658h138M99 682h128" stroke="#7A4A22" stroke-width="4"/><circle cx="120" cy="622" r="17" fill="#EE283B"/><circle cx="152" cy="614" r="20" fill="#E9A23B"/><circle cx="188" cy="620" r="18" fill="#5E9F4A"/><circle cx="214" cy="626" r="13" fill="#EE283B"/>
  {cloth(290, 704, 128, [p(3), "#AEBBF2", p(4)])}<path d="M462 704v-52c0-10 6-16 14-20v-14h36v14c8 4 14 10 14 20v52Z" fill="#CDD7E1"/><path d="M470 606h48v12h-48Z" fill="#CC1B2D"/></g>
 </svg>"""


def landing(C):
    CT = C["contact"]
    return f"""<div class="sv sv-out">
<section class="ot-hero" aria-labelledby="ot-h"><div class="ot-up">{img("o-raise", "A woman lifts both hands in worship, facing the cross at LCC", "(max-width:760px) 40vw, 25vw", eager=True, pos="50% 0")}</div><p class="ot-a">Community Outreach at Life Celebration Centre</p><div class="ot-across">{img("d-welcome", "Two women greet each other with a handshake and a smile outside the church", "100vw", eager=True, pos="50% 16%")}</div>
 <h1 id="ot-h"><span>Love God.</span> <span>Love People.</span></h1>
 <p class="ot-b">Faith comes alive when love moves beyond words, through compassion, generosity and practical care for the people around us.</p></section>
<section class="ot-heart" data-in><p>“Every act of kindness, every family supported and every community reached became another expression of God’s love.”</p><span>From LCC’s own report to the church, December 2026</span></section>
<section class="ot-care" aria-labelledby="ot-1"><figure>{img("o-hands", "Church members gather round and lay hands on people as they pray for them", "(max-width:760px) 100vw, 62vw", pos="50% 40%")}</figure><div><h2 id="ot-1"><a href="care-ministry.html">Care Ministry</a></h2><p class="dq-lead">Sometimes love looks like showing up.</p><p>Prayer, encouragement and practical help for people in a hard season.</p><a class="sv-go" href="care-ministry.html">Explore Care Ministry {GO}</a></div></section>
<section class="ot-store" aria-labelledby="ot-2">{house(k="l")}<div><h2 id="ot-2"><a href="tabitha-cornelius-store.html">The Tabitha and Cornelius Store</a></h2><p class="dq-lead">Where generosity becomes a lifeline.</p><p>Food, clothing and useful things, given by some and received by others with dignity. One small act of giving can become an answer to someone else’s need.</p><p class="sv-act"><a class="btn btn-clay" href="tabitha-cornelius-store.html">Explore the Store {GO}</a></p></div></section>
<section class="ot-dest" aria-labelledby="ot-3"><div><h2 id="ot-3"><a href="child-of-destiny.html">Child of Destiny</a></h2><p class="dq-lead">A child is more than their circumstances.</p><p>Children and young people growing in faith, learning and confidence, with a church family beside them.</p><p class="sv-act"><a class="btn btn-sun" href="child-of-destiny.html">Discover Child of Destiny {GO}</a></p></div><i aria-hidden="true"><b></b><b></b><b></b><b></b><b></b></i></section>
<section class="ot-thu ot-reh" aria-labelledby="ot-4"><div><h2 id="ot-4"><a href="rehabilitation-programme.html">Alcoholic Anonymous Rehabilitation Programme</a></h2><p class="dq-lead">Every life deserves another beginning.</p><p>Rehabilitation support and business training for people affected by alcohol and drug abuse, with training and empowerment to rebuild their lives.</p><p class="sv-act"><a class="btn btn-clay" href="rehabilitation-programme.html">See the programme {GO}</a></p></div><svg viewBox="0 0 800 560" preserveAspectRatio="xMaxYMax slice" aria-hidden="true"><path d="M110 440l44-76 44 76zM170 270l60 20-40 50zM225 480l60-30-14 74zM130 200l40 10-22 34z" fill="#AEBBF2"/><path d="M300 460h110v100H300z" fill="#3A4BB0"/><path d="M410 380h110v180H410z" fill="#AEBBF2"/><path d="M520 300h110v260H520z" fill="#CC1B2D"/><path d="M630 220h170v340H630z" fill="#FFC94D"/><circle cx="715" cy="118" r="74" fill="#FFE9BF"/></svg></section>
<section class="dq-join" aria-labelledby="ot-j"><h2 id="ot-j">Love needs hands.</h2><div><p>Tell us what you can offer: time, a skill, a listening ear.</p><p class="sv-act">{offer("any", "Offer to help")}<a class="sv-go" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
{offer_dialog(CT)}
</div>"""


def care(C):
    CT = C["contact"]
    ways = [("Sitting with", "Time beside someone who is unwell, grieving or worn out."), ("Praying with", "Bringing a need to God together, out loud or in silence."), ("Speaking hope", "The right word from Scripture, or a phone call at the right hour."), ("Lending a hand", "Food, clothing or another practical help when it is needed.")]
    shown = [("o-cups", "Two cups of tea on a table", "60% 60%"), ("o-hands", "Church members lay hands on people in prayer", "50% 40%"), ("w-women", "Two women hold hands and talk in the church courtyard", "60% 25%"), ("o-plates", "A volunteer passes a plate of hot food", "60% 40%")]
    return f"""<div class="sv sv-care">
<section class="ca-hero" aria-labelledby="h"><figure>{img("o-pray", "People stand with heads bowed as a pastor prays with his hand on a man’s shoulder", "100vw", eager=True, pos="50% 35%")}</figure><div><p class="dq-k">Care Ministry</p><h1 id="h">Love that reaches <em>beyond words</em></h1></div></section>
<section class="ca-lead"><p class="dq-lead">Sometimes love looks like showing up. A visit to someone who is unwell. Encouragement in a difficult season. A helping hand when life becomes overwhelming.</p><p>Through Care Ministry, we seek to show God’s love through compassion, presence and practical support. <a class="sv-go" href="#support">Support this ministry</a></p></section>
<section class="ca-mat" aria-labelledby="m" data-in><svg viewBox="0 0 1440 420" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><path class="r" d="M446 0 498 236M994 0 942 236M250 0 402 312M1190 0 1038 312"/><path class="m" d="M498 236Q720 262 942 236L1038 312Q720 372 402 312Z"/></svg>
 <div><h2 id="m">Four friends and a mat</h2><p>In Mark 2, a man who could not walk was carried to Jesus by four friends. When the crowd blocked the door, they went up and opened the roof.</p><p>LCC’s pastor told that story in 2026 to describe compassion: love in its working clothes, which does not give up on people. That is what we mean by care.</p></div></section>
<section class="ca-ways with" aria-labelledby="w"><h2 id="w">What care can look like</h2><ul>{"".join(f"<li><div><h3>{a}</h3><p>{b}</p></div>{img(p, t, "(max-width:760px) 30vw, 250px", pos=o)}</li>" for (a, b), (p, t, o) in zip(ways, shown))}</ul></section>
<section class="ca-who"><figure>{img("o-friends", "Two women laugh together at a table over a cup of tea", "(max-width:760px) 100vw, 40vw")}</figure><div><h2>Anyone can need it</h2><p>Strong people get tired. Families lose someone. A plan falls through. Care is for people inside the church and beyond it, whoever is carrying more than they can manage alone.</p><p>We do not share anyone’s story to show what we did.</p>
 <h3>Do you need someone?</h3><p>Call the church office, or send a private prayer request. It is read only by the pastoral team.</p><p class="sv-act"><a class="btn" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a><a class="sv-go" href="contact.html#prayer">Ask for prayer {GO}</a></p></div></section>
<section class="ca-mean" data-in><figure>{img("o-bowed", "A man and a woman stand side by side with their heads bowed in prayer", "(max-width:760px) 100vw, 46vw", pos="50% 30%")}</figure><div><p><b>Love God.</b> We care because he first cared for us.</p><p><b>Love people.</b> We care because each one is made in his image.</p></div></section>
<section class="dq-join" aria-labelledby="j"><h2 id="j">Could you show up for someone?</h2><div><p>If you are patient, trustworthy and willing to listen, tell us. The church will talk with you before you serve.</p><p class="sv-act">{offer("care", "Offer to serve in Care")}</p></div></section>
{support.care()}
{back("care-ministry.html")}
{offer_dialog(CT)}
</div>"""


def store(C):
    CT = C["contact"]
    kinds = [("Clothing", "Clean, in good repair, something you would be glad to receive."), ("Food", "Dry food that keeps well."), ("Essentials", "The everyday things a home runs on."), ("Something else", "Tell us what it is. Good things often find the right home.")]
    trip = [("Give", "You offer something good."), ("Receive", "The church takes it in with thanks."), ("Prepare", "It is checked and made ready."), ("Share", "It goes to someone who can use it."), ("Make a difference", "A need is met, and someone knows they were thought of.")]
    return f"""<div class="sv sv-store">
<section class="ts-hero" aria-labelledby="h"><div><p class="dq-k">The Tabitha and Cornelius Store</p><h1 id="h">Generosity <em>has a home</em></h1><p class="dq-lead">Some gifts carry more than their weight. They carry the message that somebody cares.</p><p class="sv-act"><a class="btn btn-clay" href="#give">Offer a gift</a><a class="sv-go" href="#support">Give by M-Pesa</a><a class="sv-go" href="#names">Why these two names?</a></p></div>{house("hs-big", "s")}</section>
<section class="ts-names" id="names" aria-labelledby="n" data-in><h2 id="n" class="sr-only">The story behind the names</h2>
 <article class="ts-t"><h3>Tabitha <small>made things</small></h3><p>She lived in Joppa and was also called Dorcas. Acts says she was “full of good works,” and when she died the widows stood weeping and held up the coats and garments she had sewn for them. Peter prayed, and she lived.</p><cite>Acts 9:36–42</cite></article>
 <svg viewBox="0 0 120 900" preserveAspectRatio="none" aria-hidden="true"><path d="M60 0C100 90 20 160 60 260S100 430 60 520 20 700 60 780s20 80 0 120"/></svg>
 <article class="ts-c"><h3>Cornelius <small>gave things</small></h3><p>He was a Roman officer in Caesarea who prayed always and gave generously to people in need. God told him that his prayers and his gifts had been noticed. Then he sent for Peter, and opened his house.</p><cite>Acts 10</cite></article>
 <p class="ts-both">Different expressions of generosity. <em>One shared heart: loving God and caring for people.</em></p></section>
<section class="ts-kinds" aria-labelledby="k"><div><h2 id="k">What you could give</h2><p>Clothing and food are the needs the church meets again and again. Here is where a good gift can begin.</p></div><ul>{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in kinds)}</ul></section>
<section class="ts-why with" data-in><figure>{support.pic("s-fold", 600, 1200, 1248, 1067, "Hands fold an orange shirt over boxes of sorted clothes", "(max-width:760px) 100vw, 49vw")}</figure><div><h2>More than a donation box</h2><p class="dq-lead">A pile of old clothes says, “This is what was left over.” A store says, “This was kept for you.”</p><p>The idea is as old as Tabitha’s sewing table: take something good, prepare it with care, and put it into the hands of someone who can use it. A jacket gets a mother through the cold season. A bag of flour buys a family a quiet week. The gift is small. Being remembered is not.</p></div></section>
<section class="ts-trip" aria-labelledby="t" data-in><h2 id="t">Follow a gift</h2><ol>{"".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in trip)}</ol></section>
<section class="ts-check" aria-labelledby="c"><h2 id="c">Before you give it, ask</h2><ul><li><b>Is it clean?</b> Washed, dried and folded.</li><li><b>Does it work?</b> Zips close, buttons are on, soles are whole.</li><li><b>Is it in date?</b> Food that is sealed and has time left.</li><li><b>Would I hand it to a friend?</b> Then it is ready.</li></ul></section>
<section class="ts-serve"><figure>{img("o-plates", "Volunteers pass plates of hot food to one another during a church mission", "(max-width:760px) 100vw, 60vw", pos="60% 40%")}<figcaption>Sharing a meal during the Rongai mission, September 2025</figcaption></figure><div><h2>To the person receiving</h2><p>You are not a project. Take what helps, and leave with your head up. One day you may be the one who gives.</p></div></section>
<section class="ts-give" id="give" aria-labelledby="g"><div class="ts-gt"><h2 id="g">Your gift can become someone’s hope</h2><p>Tell us what you have. This form starts a conversation; it does not complete a donation. Someone from the church will talk with you about bringing it in.</p><p>Prefer to talk? <a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p><p class="sv-act">{offer("store", "Or offer your time", "sv-go")}</p></div>
 <div class="ts-gf"><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate aria-labelledby="g"><input type="hidden" name="type" value="store"><div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
  <div class="sv-two">{field("s-name", "name", "Full name", req=1, auto="name", mx=100)}{field("s-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}{field("s-email", "email", "Email", auto="email", typ="email", mx=120)}
  <div class="sv-f"><label for="s-kind">Type of gift <b class="rq">*</b></label><select id="s-kind" name="kind" required aria-describedby="s-kind-e"><option value="">Choose one</option><option value="clothing">Clothing</option><option value="food">Food</option><option value="essentials">Essential items</option><option value="other">Something else</option></select><p class="sv-e" id="s-kind-e"></p></div></div>
  {field("s-what", "items", "What you would like to give", req=1, mx=600, area=2)}
  <div class="sv-f"><label for="s-how">Best way to reach you <b class="rq">*</b></label><select id="s-how" name="contact_by" required aria-describedby="s-how-e"><option value="">Choose one</option><option value="call">Phone call</option><option value="sms">Text message</option><option value="email">Email</option></select><p class="sv-e" id="s-how-e"></p></div>
  {field("s-msg", "message", "Message", mx=800, area=2)}
  <p class="sv-priv">Kept privately for the church office. Please do not send money or account details here. <a href="privacy.html">Privacy</a></p><p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>Tell the church</span></button></form>
  <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p></div></div></section>
{support.store()}
{back("tabitha-cornelius-store.html")}
{offer_dialog(CT)}
</div>"""


def destiny(C):
    CT = C["contact"]
    marks = [("Giving back", "Former students have visited the elderly in Nakuru to wash, cook and sit with them."), ("Confidence", "Finding a voice, and using it well."), ("Learning", "Opportunities to grow that a child might not otherwise have."), ("Faith", "Knowing God, and being known by a church."), ("Family", "Home visits and open conversation, because a child does not grow alone.")]
    return f"""<div class="sv sv-destiny">
<section class="cd-hero" aria-labelledby="h"><div><p class="dq-k">Child of Destiny</p><h1 id="h">Every destiny begins with <em>possibility</em></h1><p class="dq-lead">Some families mark a child’s height on the doorpost. This is a church doing the same: standing close enough to notice them grow.</p></div>
 <ol class="cd-post" aria-label="What grows">{"".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in marks)}</ol></section>
<section class="cd-who" data-in><h2>Who it is for</h2><div><p class="dq-lead">Child of Destiny is a child development project based at Deliverance Church, Nakuru. Its heart is simple: a child from a low-income home deserves room to grow in every part of life.</p><p>The aim is wider than school fees. It is a young person who knows God, can stand up in a room, and has adults they can trust.</p></div></section>
<section class="cd-four" aria-labelledby="f" data-in><div><h2 id="f">Growing in four directions</h2><blockquote><p>And Jesus increased in wisdom and stature, and in favour with God and man.</p><cite>Luke 2:52, KJV</cite></blockquote></div>
 <ul><li><b>Wisdom</b><span>A mind that is curious, and a reason to keep learning.</span></li><li><b>Stature</b><span>A body that is fed, healthy and safe.</span></li><li><b>Favour with God</b><span>A faith the child owns, not one they borrow.</span></li><li><b>Favour with people</b><span>Friendship, manners, courage and a kind word for others.</span></li></ul></section>
<section class="cd-need"><h2>What a child remembers</h2><div><p class="dq-lead">Years later, few people can recall a programme. They remember a person.</p><p>The teacher who waited while they found the word. The aunt at church who asked about the exam, and asked again when the results came. The leader who came to the house and drank tea with their mother.</p><p>That is the work: adults who keep turning up, long enough for a child to believe they matter.</p></div></section>
<section class="cd-then" aria-labelledby="t"><h2 id="t">They come back</h2><div><p class="dq-lead">Young adults who grew up in the project still gather in Nakuru. They have held a homecoming at the church and gone out together to serve other people.</p><p>In July 2026 a letter was read in church from a graduate who had joined as a small child. It called the project more than a programme, and spoke of wanting to give back.</p>
 <ul><li><a href="https://www.youtube.com/watch?v=7dB3TQ5fYdY" rel="noopener" target="_blank"><b>The 2024 homecoming</b><span>Watch the former students’ video</span></a></li><li><a href="https://www.youtube.com/watch?v=4BerLoBzask" rel="noopener" target="_blank"><b>A day with the elderly at Makuti</b><span>Watch the former students’ video</span></a></li></ul></div></section>
<section class="cd-safe"><h2>Children come first</h2><div><p>A child’s name, face and story belong to them. We guard all three, and share a photograph only when a parent or guardian has agreed.</p><p>To ask about a child, please speak to the church office in person or by phone. Do not send a child’s name, school or photograph through this website.</p><p class="sv-act"><a class="btn" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
<section class="dq-join" aria-labelledby="j"><h2 id="j">Stand beside a child as they grow</h2><div><p>If you would like to help, tell us how. Anyone who serves with children meets the church first.</p><p class="sv-act">{offer("destiny", "Ask about helping")}</p></div></section>
{back("child-of-destiny.html")}
{offer_dialog(CT)}
</div>"""


def hut(x, y, w, fill, roof, door="#F5F7FA", cls=""):
    """One small house for the illustrated neighbourhood. x, y: middle of the base."""
    h = w * .62
    return (f'<g{f" class={cls}" if cls else ""}><path d="M{x - w / 2:.0f} {y}V{y - h:.0f}H{x + w / 2:.0f}V{y}Z" fill="{fill}"/><path d="M{x - w * .62:.0f} {y - h:.0f}L{x} {y - h - w * .5:.0f}L{x + w * .62:.0f} {y - h:.0f}Z" fill="{roof}"/>'
            f'<path d="M{x - w * .11:.0f} {y}V{y - h * .56:.0f}H{x + w * .11:.0f}V{y}Z" fill="{door}"/></g>')


def neighbourhood():
    """An imagined neighbourhood. No house here stands for a real address or a real group."""
    plain = [(96, 150, 58), (196, 116, 50), (330, 104, 54), (610, 120, 58), (704, 196, 48), (84, 300, 50), (640, 300, 54), (700, 440, 50), (214, 640, 52), (354, 700, 54), (560, 676, 58), (690, 610, 50), (80, 640, 46)]
    lit = [(236, 260, 70), (556, 214, 66), (590, 520, 72), (396, 590, 64)]
    ways = "".join(f'<path d="M{x} {y - 10}Q{(x + 390) / 2 + dx} {(y + 400) / 2} 390 400"/>' for (x, y, w), dx in zip(lit, (30, -34, 26, -30)))
    return f"""<svg viewBox="0 0 780 760" role="img" aria-label="Illustration of a neighbourhood: small houses along winding streets, some with lit doors, joined by paths to a church in the middle">
 <rect width="780" height="760" fill="#E6EBF2"/><g fill="none" stroke="#fff" stroke-linecap="round"><path stroke-width="34" d="M-20 360C160 330 250 430 390 410S640 360 800 400"/><path stroke-width="26" d="M430 -20C400 140 470 260 390 410S450 640 420 780M-20 200C120 190 220 210 420 170S680 210 800 250M-20 560C140 530 260 560 410 540S650 570 800 530"/></g>
 <g class="hc-ways">{ways}<path class="hc-mine" d="M160 396Q270 360 390 400"/></g>
 {"".join(hut(x, y, w, "#CDD7E1", "#AEBBD2") for x, y, w in plain)}{"".join(hut(x, y, w, "#24338A", "#060555", "#FFD98A") for x, y, w in lit)}
 <g><path d="M340 430V350H440V430Z" fill="#fff" stroke="#060555" stroke-width="5"/><path d="M326 352 390 296l64 56Z" fill="#060555"/><path d="M390 296V252M374 268h32" stroke="#CC1B2D" stroke-width="7"/><path d="M376 430v-38q14-18 28 0v38Z" fill="#CC1B2D"/><text x="390" y="462" text-anchor="middle">LCC</text></g>
 {hut(160, 416, 92, "#CC1B2D", "#8E1020", "#FFD98A", "hc-hut")}<text x="160" y="450" text-anchor="middle" class="hc-you" id="hc-you">Your home</text></svg>"""


def homes(C):
    CT = C["contact"]
    rooms = [("Come in", "Shoes at the door, tea on the way, and somebody who already knows your name.", '<path d="M14 26h34v14a12 12 0 0 1-12 12H26a12 12 0 0 1-12-12ZM48 29h5a6 6 0 0 1 0 12h-5M24 18q-4-5 0-10M36 18q-4-5 0-10"/>'),
             ("Open the Bible", "One passage, read aloud, then the honest question: what does this look like on Tuesday?", '<path d="M32 18C24 11 14 11 8 13v36c6-2 16-2 24 5 8-7 18-7 24-5V13c-6-2-16-2-24 5ZM32 18v36"/>'),
             ("Pray", "For the exam, the rent, the new baby, the neighbour. Small enough that everyone gets a turn.", '<path d="M32 56V14M32 14c-3-7-9-6-9 1v18L12 44v12M32 14c3-7 9-6 9 1v18l11 11v12"/>'),
             ("Stay a while", "The talking after the last amen is often where people are really looked after.", '<path d="M10 44h44M16 44V28M48 44V28M24 44v12M40 44v12M22 34h20M26 24a6 6 0 0 1 12 0"/>')]
    r = "".join(f'<li><svg viewBox="0 0 64 64" aria-hidden="true">{ic}</svg><h3>{a}</h3><p>{b}</p></li>' for a, b, ic in rooms)
    return f"""<div class="sv sv-home">
<section class="hc" aria-labelledby="h"><div><p class="dq-k">Home Churches</p><h1 id="h">Church, closer <em>to home</em></h1><p class="dq-lead">A Sunday crowd can lift your heart. A living room can learn your name. Home churches bring worship, prayer and friendship to the streets where we live.</p><p class="sv-act"><a class="btn btn-clay" href="#near">Find people near you</a><a class="sv-go" href="#evening">See what an evening is like</a></p></div>
 <figure>{img("o-embrace", "Two women greet each other with a wide smile and a hug", "(max-width:760px) 90vw, 44vw", eager=True, pos="26% 40%")}</figure></section>
<section class="hc-wed" aria-label="When home churches meet"><p>Wednesdays, 5:30 pm</p><div><p class="dq-lead">Home church Bible study cells meet midweek, {prayer_page.when(C, "home-churches")}.</p><p>Small groups are led by Rev. Gabriel Ngugi, Associate Pastor. To find one, call <a href="tel:+254721723924">0721 723 924</a> or use the form below.</p></div></section>
<section class="hc-old" data-in><p>“Breaking bread from house to house.”</p><div><cite>Acts 2:46, KJV</cite><p>The first believers had no building of their own. They met in the temple courts, then went home and carried on: same faith, smaller table. The church has been gathering in houses ever since.</p></div></section>
<section class="hc-eve" id="evening" aria-labelledby="ev" data-in><h2 id="ev">One house, one evening</h2><div class="hc-house"><i aria-hidden="true"></i><ol>{r}</ol></div><p class="dq-small">Every home has its own way of doing things. These four are the heart of it.</p></section>
<section class="hc-why"><figure>{img("d-hands", "A woman stands with her eyes closed and her hands clasped in prayer", "(max-width:760px) 80vw, 34vw", pos="50% 30%")}</figure><div><h2>What a small room can do</h2><dl><div><dt>You are known</dt><dd>Not a face in a row. Someone remembers what you asked them to pray for.</dd></div><div><dt>You can ask</dt><dd>The question you would never put to a preacher is easy to ask across a table.</dd></div><div><dt>You are missed</dt><dd>When you do not come, somebody notices, and calls.</dd></div><div><dt>You grow</dt><dd>You read, you pray aloud, you welcome the next new person. Faith gets used.</dd></div></dl></div></section>
<section class="hc-near" id="near" aria-labelledby="n"><figure>{neighbourhood()}<figcaption>An illustrated neighbourhood, not a map of real meeting places.</figcaption></figure>
 <div><h2 id="n">Who is near you?</h2><p>Tell us which part of town you call home. Someone from the church will talk with you about fellowship close by.</p>
 <div><form class="sv-form" action="api/submit.php" method="post" data-serve novalidate aria-labelledby="n"><input type="hidden" name="type" value="home"><div class="sv-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
  {field("h-area", "place", "Your estate or area", req=1, mx=80, hint="The name of the neighbourhood is enough. Please leave out your house number.")}
  <div class="sv-two">{field("h-name", "name", "Full name", req=1, auto="name", mx=100)}{field("h-phone", "phone", "Phone number", req=1, auto="tel", typ="tel", mx=20)}
  <div class="sv-f"><label for="h-wish">I would like to <b class="rq">*</b></label><select id="h-wish" name="wish" required aria-describedby="h-wish-e"><option value="">Choose one</option><option value="join">Join a home church</option><option value="host">Talk about opening my home</option><option value="ask">Ask a question first</option></select><p class="sv-e" id="h-wish-e"></p></div>
  {field("h-when", "availability", "Days that suit you", mx=200)}</div>
  {field("h-msg", "message", "Anything you would like to add", mx=800, area=2)}
  <p class="sv-priv">Kept privately for the church office. <a href="privacy.html">Privacy</a></p><p class="sv-status" role="status" aria-live="polite"></p><button class="btn btn-clay" type="submit"><span>Introduce me</span></button></form>
  <div class="sv-done" hidden><h2 tabindex="-1">Thank you<span data-who></span>.</h2><p data-msg></p></div></div></div></section>
<section class="dq-join" aria-labelledby="j"><h2 id="j">Have you got a kettle and a few chairs?</h2><div><p>A home does not need to be large or tidy to become a place of prayer. If you have wondered about opening yours, let us talk.</p><p class="sv-act"><a class="btn btn-clay" href="#near" data-wish="host">Talk about hosting</a><a class="sv-go" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a></p></div></section>
</div>"""


def pages(C):
    return [
        ("community-outreach.html", "Community Outreach", "Love God. Love People. Care Ministry, the Tabitha and Cornelius Store, Child of Destiny and the rehabilitation programme at LCC Nakuru.", upgrade_pages.outreach(C, house, offer, offer_dialog)),
        ("care-ministry.html", "Care Ministry", "Care Ministry at LCC Nakuru: compassion, presence and practical support for people in a difficult season.", care(C)),
        ("tabitha-cornelius-store.html", "The Tabitha and Cornelius Store", "Generosity has a home at LCC Nakuru. The story behind the names, what you could give, and how to offer a gift.", store(C)),
        ("child-of-destiny.html", "Child of Destiny", "Child of Destiny at LCC Nakuru, since December 2003: faith, education, health and talent for children, and how to support them.", upgrade_pages.destiny(C, back)),
        ("home-churches.html", "Home Churches", "Home churches at Life Celebration Centre (LCC) Nakuru: worship, prayer and friendship close to where you live. Tell us your neighbourhood.", homes(C)),
    ]
