"""Homepage: Our mission, and Partner with us beneath it. The mission sentence comes from data/content.json, word for word."""
import html, re
CSS = '\n<link rel="stylesheet" href="assets/css/mission.css">'
JS = '\n<script src="assets/js/mission.js" defer></script>'
e = html.escape


def sentence(q):
    m = re.fullmatch(r"(To )(bring)( .*?, )(empower)( .*?, )(and )(commission)( .*)", q)
    if not m: return e(q)
    a = [e(x) for x in m.groups()]
    return f'<span class="mi-1">{a[0]}<b>{a[1]}</b>{a[2]}</span><span class="mi-2"><b>{a[3]}</b>{a[4]}</span><span class="mi-3">{a[5]}<b>{a[6]}</b> <i>{a[7].strip()}</i></span>'


def pic(n, k, a, b, size, alt):
    return f'<span class="mi-p mi-p{k}"><img src="assets/img/mission/{n}-{a}.webp" srcset="assets/img/mission/{n}-{a}.webp {a}w, assets/img/mission/{n}-{b}.webp {b}w" sizes="(max-width:760px) 46px, {size}" width="{b}" height="{b}" alt="{alt}" loading="lazy" decoding="async"></span>'


def body(C):
    g = C["giving_partner"]; n, a = e(g["mpesa_paybill"]), e(g["mpesa_account"])
    return f"""<section class="mi" aria-labelledby="about-h"><div class="mi-s">
 <p class="mi-k">Our mission</p>
 <h2 id="about-h"><span>Who </span><span>we are</span></h2>
 <svg class="mi-l" viewBox="0 0 1240 683" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M246 350C320 292 300 176 392 176H1040C1120 176 1163 168 1163 209C1163 330 1090 322 1010 322H520C440 322 436 360 436 412C436 480 480 474 560 474H1100C1180 474 1190 500 1190 560V900"/></svg>
 {pic("bring", 1, 320, 640, "290px", "Two women greeting each other warmly outside the church")}
 {pic("empower", 2, 180, 360, "154px", "Women seated together, reading and taking notes")}
 {pic("commission", 3, 180, 360, "144px", "An LCC outreach volunteer talking with a young man at a market")}
 <p class="mi-q">{sentence(C["site"]["mission"])}</p>
 <p class="mi-a"><a class="btn btn-sun" href="about.html">About LCC</a></p>
</div></section>

<section class="pw" aria-labelledby="pw-h"><div class="pw-s">
 <svg class="mi-l" viewBox="0 0 1240 80" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M1190 0C1190 40 1180 60 1130 60H4"/></svg>
 <div><h2 id="pw-h">Partner <br>with us</h2><p>Partner with us through</p></div>
 <div class="pw-d"><div class="pw-n"><span class="pw-k">Paybill</span><strong class="pw-v">{n}</strong><button type="button" data-pw="{n}" data-ok="Paybill copied">Copy Paybill</button></div>
 <div class="pw-r"><span class="pw-k">Account number</span><strong class="pw-v">{a}</strong><button type="button" data-pw="{a}" data-ok="Account number copied">Copy account number</button></div></div>
 <span class="pw-say" role="status"></span>
</div></section>"""
