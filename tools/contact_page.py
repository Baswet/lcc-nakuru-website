"""contact.html. Design record: research/lcc-contact/ (not deployed).
The map is drawn by tools/contact_map.py from OpenStreetMap; both forms post to api/submit.php as before."""
import html
import church_parts

e = lambda s: html.escape(str(s), quote=True)
GO = '<span aria-hidden="true">→</span>'
MESSAGE = """<form class="form" id="message" action="api/submit.php" method="post" data-form="contact" novalidate>
   <h2>Write to us</h2>
   <p class="cq-note">For questions, serving, visiting or anything else. It goes to the church office.</p>
   <input type="hidden" name="type" value="contact">
   <div class="field"><label for="c-name">Your name</label><input id="c-name" name="name" autocomplete="name" required maxlength="100"></div>
   <div class="field"><label for="c-email">Email or phone</label><input id="c-email" name="reply" autocomplete="email" required maxlength="120"></div>
   <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="message" required maxlength="3000"></textarea></div>
   <div class="hp" aria-hidden="true"><label for="c-web">Website</label><input id="c-web" name="website" tabindex="-1" autocomplete="off"></div>
   <button class="btn btn-solid" type="submit">Send message</button>
   <div class="form-status" role="status" aria-live="polite"></div>
  </form>"""
PRAYER = """<form class="form" id="prayer" action="api/submit.php" method="post" data-form="prayer" novalidate>
   <h2>Ask us to pray</h2>
   <p class="cq-note">Your request is private. It is never published. You choose who may read it.</p>
   <input type="hidden" name="type" value="prayer">
   <div class="field"><label for="p-name">Your name <span>(optional)</span></label><input id="p-name" name="name" autocomplete="name" maxlength="100"></div>
   <div class="field"><label for="p-reply">Email or phone <span>(optional, if you'd like a call back)</span></label><input id="p-reply" name="reply" maxlength="120"></div>
   <div class="field"><label for="p-msg">How can we pray for you?</label><textarea id="p-msg" name="message" required maxlength="3000"></textarea></div>
   <div class="field"><label for="p-share">Who may read it?</label><select id="p-share" name="share"><option value="pastors">Only the pastors</option><option value="team">The pastors and the prayer team</option></select></div>
   <div class="check"><input type="checkbox" id="p-ok" name="consent" value="1" required><label for="p-ok">I agree that the people I chose may read this request and contact me if I gave my details.</label></div>
   <div class="hp" aria-hidden="true"><label for="p-web">Website</label><input id="p-web" name="website" tabindex="-1" autocomplete="off"></div>
   <button class="btn btn-clay" type="submit">Send prayer request</button>
   <div class="form-status" role="status" aria-live="polite"></div>
  </form>"""
ARRIVE = [
    ("assets/photos/handshake-welcome", (640, 1280), "Two people shake hands outside the church while another looks on", "A greeting outside the church"),
    ("assets/img/events/sanctuary-service", (800, 1400), "The sanctuary during a service, with the congregation standing before the stage", "Inside the sanctuary"),
]


def render(CT, SO, services, faq, sun_text):
    dest = "https://www.google.com/maps/dir/?api=1&amp;destination=Deliverance+Church+Nakuru+%28Main+Church%29%2C+General+Kariba+Street%2C+Nakuru"
    user, dom = CT["email"].split("@")
    pics = "".join(f'<figure class="cq-a{i+1}"><img src="{s}-{w[1]}.webp" srcset="{s}-{w[0]}.webp {w[0]}w, {s}-{w[1]}.webp {w[1]}w" sizes="(max-width:760px) 92vw, 50vw" width="{w[1]}" height="{round(w[1] / 1.5)}" alt="{e(a)}" loading="lazy" decoding="async"><figcaption>{e(c)}</figcaption></figure>' for i, (s, w, a, c) in enumerate(ARRIVE))
    faqs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in faq)
    return f"""
<section class="cq-map"><div class="cq-plan"><img src="assets/img/contact/kariba-street-map.svg" width="1440" height="900" alt="Street map: LCC stands on the north side of General Kariba Street, opposite Uhuru Street, west of Afraha Stadium" fetchpriority="high">
 <span class="cq-st s1" aria-hidden="true">General Kariba Street</span><span class="cq-st s2" aria-hidden="true">Uhuru Street</span><span class="cq-st s3" aria-hidden="true">West Road</span><b class="cq-here" aria-hidden="true">LCC</b></div>
 <div class="cq-panel"><h1>Come and <em>find us.</em></h1>
  <p>{e(CT['street'])}, {e(CT['city'])}. Look for us opposite Uhuru Street, a short way west of Afraha Stadium.</p>
  <p class="cq-acts"><a class="btn btn-clay" href="{dest}" rel="noopener" target="_blank">Get directions</a><a class="btn" href="visit.html">Plan your visit</a></p></div>
 <p class="cq-osm">Map data © <a href="https://www.openstreetmap.org/copyright" rel="noopener" target="_blank">OpenStreetMap contributors</a></p>
</section>

<section class="cq-call" aria-label="Phone and email"><p>Call the church</p>
 <a class="cq-num" href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a>
 <div class="cq-mail"><a href="mailto:{e(CT['email'])}">{e(user)}<wbr>@{e(dom)}</a><span>{e(CT['postal'])}</span></div>
</section>

{church_parts.phones()}

<section class="cq-write"><div class="cq-msg">{MESSAGE}</div><div class="cq-pray">{PRAYER}</div></section>

<section class="cq-arrive"><div class="cq-a-t"><h2>You will find people here</h2><p>{e(sun_text)}, every Sunday. Come a little early and say hello.</p><p><a class="cq-go" href="services.html">Service times {GO}</a></p></div>{pics}</section>

<section class="cq-more"><div class="cq-in">
 <div class="cq-faq"><h2>Before you ask</h2>{faqs}</div>
 <div class="cq-social"><h2>See us through the week</h2><ul>
  <li><a href="{e(SO['youtube'])}" rel="noopener" target="_blank"><b>YouTube</b><span>Services and worship, live and recorded</span></a></li>
  <li><a href="{e(SO['facebook'])}" rel="noopener" target="_blank"><b>Facebook</b><span>Notices, posters and photographs</span></a></li>
  <li><a href="{e(SO['instagram'])}" rel="noopener" target="_blank"><b>Instagram</b><span>@lccnakuru</span></a></li></ul></div>
</div></section>
"""
