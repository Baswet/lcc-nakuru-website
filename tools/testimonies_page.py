"""Testimonies: homepage section and testimonies.html.

A testimony is shown only when its record in data/content.json ("testimonies.items") has
"approved": true AND "consent": true. Until one exists the pages show Scripture, themes and an invitation.
No sample or invented story is ever generated. assets/js/site.js draws the approved stories.
"""
import html, json
import prayer_page

e = lambda s: html.escape(str(s), quote=True)
THEMES = [
    ("salvation", "Salvation", "How did you come to faith in Christ?", "And he hath put a new song in my mouth, even praise unto our God.", "Psalm 40:3"),
    ("healing", "Healing", "Where has God brought you healing?", "O LORD my God, I cried unto thee, and thou hast healed me.", "Psalm 30:2"),
    ("provision", "Provision", "When did God meet your need?", "But my God shall supply all your need according to his riches in glory by Christ Jesus.", "Philippians 4:19"),
    ("family", "Family", "What has God done in your home?", "As for me and my house, we will serve the LORD.", "Joshua 24:15"),
    ("deliverance", "Deliverance", "What did God bring you out of?", "I sought the LORD, and he heard me, and delivered me from all my fears.", "Psalm 34:4"),
    ("prayer", "Answered prayer", "Which prayer did God answer?", "But verily God hath heard me; he hath attended to the voice of my prayer.", "Psalm 66:19"),
    ("other", "Thanksgiving", "What are you thankful for?", "In every thing give thanks.", "1 Thessalonians 5:18"),
]
VERSES = [
    ("And they overcame him by the blood of the Lamb, and by the word of their testimony.", "Revelation 12:11"),
    ("Come and hear, all ye that fear God, and I will declare what he hath done for my soul.", "Psalm 66:16"),
    ("Let the redeemed of the LORD say so, whom he hath redeemed from the hand of the enemy.", "Psalm 107:2"),
    ("Go home to thy friends, and tell them how great things the Lord hath done for thee.", "Mark 5:19"),
    ("One generation shall praise thy works to another, and shall declare thy mighty acts.", "Psalm 145:4"),
]
TAIL = '<svg class="tq-tail" viewBox="0 0 170 160" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path d="M28 0 0 33C34 62 50 108 50 160H170C170 88 104 28 28 0Z"/></svg>'


def approved(C):
    items = (C.get("testimonies") or {}).get("items") or []
    return [t for t in items if t.get("approved") is True and t.get("consent") is True and t.get("id") and t.get("title") and (t.get("story") or t.get("sections") or t.get("video"))]


def data(C):
    keys = ("id", "title", "category", "excerpt", "story", "name", "anonymous", "photo", "video", "start", "date", "source", "sections", "quote", "verse", "approved", "consent")
    js = json.dumps([{k: t[k] for k in keys if k in t} for t in approved(C)], ensure_ascii=False).replace("<", "\\u003c")
    return f'<script type="application/json" data-tq-items>{js}</script>'


def home(C):
    slides = "".join(f'''
     <div class="tq-slide{' on' if not i else ''}" data-slide><blockquote>{e(v)}</blockquote><p class="tq-ref">{e(r)} <span>King James Version</span></p></div>''' for i, (v, r) in enumerate(VERSES))
    return f'''
<section class="tq-home" id="testimonies" aria-labelledby="tq-home-h" data-carousel data-tq-home>
 <div class="tq-poster">
  <div class="tq-top">
   <h2 id="tq-home-h">Stories of God’s Faithfulness</h2>
   <p>What God has done, told by the people of Life Celebration Centre.</p>
  </div>
  <div class="tq-mark">{TAIL}
   <div class="tq-slides">{slides}
   </div>
   <div class="tq-nav" data-carousel-nav hidden><button type="button" data-prev aria-label="Previous">←</button><span data-count></span><button type="button" data-next aria-label="Next">→</button></div>
  </div>
  <div class="tq-foot">
   <div class="tq-say"><p data-tq-note>Our first stories will appear here once each writer and the church office have said yes.</p>
    <p class="tq-act"><a class="btn btn-clay" href="testimonies.html">Read all testimonies</a><a class="btn" href="testimonies.html#share">Share your story</a></p></div>
   <figure class="tq-pic" data-tq-pic><img src="assets/photos/fellowship-circle-1280.webp" alt="Seen from above, LCC members stand hand in hand in one large circle on a green field" width="1280" height="853" loading="lazy"></figure>
  </div>
  <p class="sr-only" aria-live="polite" data-live></p>
 </div>
 {data(C)}
</section>'''


def page(C, S):
    CT = C["contact"]
    tel, tel_i, mail = e(CT["phone"]), e(CT["phone_intl"]), e(CT["email"])
    filt = '<button type="button" data-f="all" aria-pressed="true">Everything</button>' + "".join(
        f'<button type="button" data-f="{k}" aria-pressed="false">{e(n)}</button>' for k, n, *_ in THEMES)
    tiles = "".join(f'''
   <a class="tq-tile c-{k}" data-c="{k}" href="#share" data-theme="{k}"><b>{e(n)}</b><span>{e(q)}</span><small>“{e(v)}” {e(r)}</small><i>Tell this story</i></a>''' for k, n, q, v, r in THEMES)
    opts = "".join(f'<option value="{k}">{e(n)}</option>' for k, n, *_ in THEMES)
    return prayer_page.top(C) + f'''
<div class="tq-page">
 <section class="tq-hero is-half" id="testimonies" aria-labelledby="tq-h">
  <h2 id="tq-h">Stories of God’s Faithfulness</h2>
  <div class="tq-hero-b">
   <p>What God has done in the lives of the people of LCC. Every story here is published with the writer’s permission and the approval of the church office.</p>
   <img src="assets/photos/baptism-1280.webp" alt="A baptism in the water at Life Celebration Centre, with members watching" width="1280" height="853">
  </div>
 </section>

 <section class="tq-index" id="stories" aria-labelledby="tq-i-h">
  <h2 id="tq-i-h">The stories</h2>
  <div class="tq-filter" role="group" aria-label="Choose a theme" data-tq-filter>{filt}</div>
  <p class="tq-status" role="status" aria-live="polite" data-tq-status></p>
  <div class="tq-grid" data-tq-grid>
   <div class="tq-tile tq-note"><b>Note:</b><span>No testimony has been published here yet.</span><small>Yours could be the first. Choose a theme and tell us what God has done.</small></div>{tiles}
   <a class="tq-tile c-watch" data-c="" href="sermons.html"><b>Meanwhile</b><span>Watch Sunday messages and worship from LCC.</span><i>Sermons</i></a>
   <a class="tq-tile c-talk" data-c="" href="#prayer"><b>Still waiting?</b><span>If you are still praying for your own story, let us pray with you.</span><i>Send a prayer request</i></a>
  </div>
 </section>

 <article class="tq-read" id="story" data-tq-read hidden tabindex="-1" aria-labelledby="tq-r-h"></article>

 <section class="tq-share" id="share" aria-labelledby="share-h">
  <h2 id="share-h">Share your story</h2>
  <div class="tq-card">
   <div class="tq-how">
    <h3>What has God done for you?</h3>
    <p>Write it in your own words. You can stay anonymous.</p>
    <h4>Steps:</h4>
    <ol><li>Write your testimony on this card.</li><li>Press the button. It goes privately to the church office.</li><li>The church office reads it and contacts you before anything is published.</li></ol>
    <h4>Tips:</h4>
    <ul><li>Say what life was like before, what happened, and what changed.</li><li>Leave out other people’s names unless they have agreed.</li><li>If you have a photo or video, mention it and we will ask you for it.</li></ul>
    <p class="tq-call">Rather talk? <a href="tel:{tel_i}">{tel}</a></p>
   </div>
   <div class="tq-addr">
    <svg class="tq-stamp" viewBox="0 0 170 104" aria-hidden="true" focusable="false"><g fill="none" stroke="var(--ink)" stroke-width="1.6" opacity=".55"><circle cx="38" cy="52" r="30"/><circle cx="38" cy="52" r="20"/><path d="M70 36c12-8 20 8 32 0s20 8 32 0M70 50c12-8 20 8 32 0s20 8 32 0M70 64c12-8 20 8 32 0s20 8 32 0"/></g><g transform="rotate(5 128 50)"><rect x="92" y="6" width="70" height="88" fill="var(--paper-2)" stroke="var(--brand)" stroke-width="3" stroke-dasharray="5 4"/><rect x="99" y="13" width="56" height="74" fill="var(--brand)"/><path d="M127 24v44M113 38h28" stroke="var(--tint)" stroke-width="6"/><text x="127" y="82" text-anchor="middle" font-size="10" font-weight="700" fill="var(--paper-2)" font-family="sans-serif">LCC</text></g></svg>
    <form class="form tq-form" action="api/submit.php" method="post" data-form="testimony" data-tq-form data-mail="{mail}" novalidate>
     <input type="hidden" name="type" value="testimony">
     <div class="tq-two"><div class="field"><label for="t-title">Title</label><input id="t-title" name="title" required maxlength="120" autocomplete="off"></div>
     <div class="field"><label for="t-cat">Theme</label><select id="t-cat" name="category" required><option value="">Choose a theme</option>{opts}</select></div></div>
     <div class="field"><label for="t-story">Your testimony</label><textarea id="t-story" name="message" required maxlength="6000" rows="6"></textarea></div>
     <div class="tq-two"><div class="field"><label for="t-name">Your name <span>(optional)</span></label><input id="t-name" name="name" autocomplete="name" maxlength="100"></div>
     <div class="field"><label for="t-reply">Phone or email (private)</label><input id="t-reply" name="reply" required maxlength="120"></div></div>
     <div class="check"><input type="checkbox" id="t-anon" name="anonymous" value="1"><label for="t-anon">If it is published, show me as “Anonymous”</label></div>
     <div class="check"><input type="checkbox" id="t-ok" name="consent" value="1" required><label for="t-ok">I allow LCC to read this and, if approved, to publish it on this website. It may be shortened.</label></div>
     <p class="tq-act"><button class="btn btn-clay" type="submit">Send my testimony</button><button class="btn" type="button" data-tq-copy>Copy my text</button></p>
     <div class="hp" aria-hidden="true"><label for="t-web">Website</label><input id="t-web" name="website" tabindex="-1" autocomplete="off"></div>
     <div class="form-status" role="status" aria-live="polite"></div>
    </form>
   </div>
  </div>
 </section>
 {data(C)}
</div>''' + prayer_page.close(C)
