"""The Give page: one table. The courtyard photograph stands on a long line, and the three ways to give are set on it.
Styles: tools/give.src.css, compiled into assets/css/give.css. Behaviour: assets/js/give.js. Record: research/give-page/RECORD.md.

M-Pesa: numbers appear only when giving.verified is true in data/content.json (assets/js/site.js draws the same panel when the office
confirms them in the admin area; keep numbers() and that function alike). Until then the public page sends people to the office.
The number, account and cheque name come from page 2 of the church's information brochure; approved for publication on 29 December 2026.
Never keep a number in this code. 247247 is never for general giving: with one account it is We-Care welfare, and with the account in
"giving_child_of_destiny" it is Child of Destiny Community Outreach, shown only in destiny() below (church instruction, 29 December 2026).
222111 belongs to a 2025 event.
`python tools/give_page.py` writes research/give-page/preview-mpesa.html, a private look at the finished panel with worded placeholders.
"""
import re

from found_pages import GO, ROOT, e

J, V = "assets/img/loop-journey/", "assets/img/serve/"


def css():
    s = (ROOT / "tools/give.src.css").read_text(encoding="utf-8")
    s = re.sub(r"\[([\d.]+),([\d.]+)\]", r"max(\1px,calc(\2*var(--u)))", s)
    s = re.sub(r"\[(-?[\d.]+)\]", r"calc(\1*var(--u))", s)
    (ROOT / "assets/css/give.css").write_text(s, encoding="utf-8", newline="\n")


# one icon family: 24 grid, one line weight, round ends
ICON = {
    "person": "M4 20V10l8-6 8 6v10M4 20h16M9.5 20v-5a2.5 2.5 0 0 1 5 0v5",
    "phone": "M8 2.8h8a1.4 1.4 0 0 1 1.4 1.4v15.6a1.4 1.4 0 0 1-1.4 1.4H8a1.4 1.4 0 0 1-1.4-1.4V4.2A1.4 1.4 0 0 1 8 2.8ZM10.4 18.4h3.2M9.6 7h4.8M9.6 10h4.8",
    "call": "M6.2 3.6 9 4.4l1.2 3.8-2 1.7a11.5 11.5 0 0 0 5.9 5.9l1.7-2 3.8 1.2.8 2.8c.1 1.5-1.2 2.7-2.7 2.6C10.2 19.8 4.2 13.8 3.6 6.3 3.5 4.8 4.7 3.5 6.2 3.600Z",
    "worship": "M5 3.5c0 5 2.8 7.5 7 7.5s7-2.5 7-7.5M12 11v9.5M12 2.800a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z",
    "outreach": "M12 3.2a8.8 8.8 0 1 0 0 17.6 8.8 8.8 0 0 0 0-17.6ZM3.2 12h17.6M12 3.2c5 4.8 5 12.8 0 17.6M12 3.2c-5 4.8-5 12.8 0 17.6",
    "discipleship": "M12 6.500C10 4.8 7 4.3 3.5 4.500v13.800c3.5-.2 6.5.3 8.5 2 2-1.7 5-2.2 8.5-2V4.500C17 4.3 14 4.8 12 6.500ZM12 6.500v13.8",
}


def ico(k):
    return f'<svg class="gp-i" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="{ICON[k]}"/></svg>'


def numbers(rows, cheque=""):
    """rows: (kind, number, account)"""
    li = "".join(f'<dl><div class="n"><dt>{e(k)} number</dt><dd>{e(n)}</dd><button type="button" data-gcopy="{e(n)}">Copy number</button></div>'
                 f'<div><dt>Account</dt><dd>{e(a)}</dd><button type="button" data-gcopy="{e(a)}">Copy account</button></div></dl>' for k, n, a in rows)
    return (f'<div class="gp-mp is-set" data-cms="giving"><h3>Give your tithes and offerings by M-Pesa.</h3><div class="gp-nos">{li}</div>'
            '<ol><li><span>Open M-Pesa and choose <span class="nw">Lipa na M-Pesa</span>, then Pay Bill.</span></li><li>Enter the Paybill number, then type the account exactly as it is written here.</li><li>Enter the amount. Check the name M-Pesa shows you before you confirm.</li></ol>'
            + (f'<p class="gp-chq">Giving by cheque? Make it payable to <b>{e(cheque)}</b>. For welfare giving, please use the <a href="we-care.html">We-Care</a> details.</p>' if cheque else "") + '<p class="gp-said" role="status"></p></div>')


def mpesa(C):
    g, CT = C["giving"], C["contact"]
    if g.get("verified") and g.get("mpesa_paybill"):
        return numbers([("M-Pesa Paybill", g["mpesa_paybill"], g["mpesa_account"])], g.get("cheque", ""))
    return (f'<div class="gp-mp" data-cms="giving"><h3>Ask the office for the official number.</h3><p>Call before you send anything. The church office will tell you the number and the account to use.</p>'
            f'<p class="gp-tel"><a href="tel:{e(CT["phone"].replace(" ", ""))}">{e(CT["phone"])}</a></p>'
            f'<p><a class="gp-b" href="tel:{e(CT["phone"].replace(" ", ""))}">Call for the M-Pesa number</a></p></div>')


def destiny(C):
    g = C["giving_child_of_destiny"]
    row = lambda k, v, w: f'<div><dt>{k}</dt><dd><b>{e(v)}</b><button type="button" data-gcopy="{e(v)}">Copy {w}<span class="sr-only"> {e(v)}</span></button></dd></div>'
    return f"""<section class="gd" id="child-of-destiny" aria-labelledby="gd-h">
 <figure><img src="assets/img/cod/hands-800.webp" alt="A young footballer in a blue shirt, hands clasped, with a white and a yellow wristband" width="800" height="624" loading="lazy" decoding="async"></figure>
 <div class="gd-say"><p class="gd-k">Community Outreach</p><h2 id="gd-h">Child of Destiny</h2><p>Help a child in Nakuru to learn, stay well, play and grow in faith. Gifts made here support Child of Destiny’s Community Outreach.</p><p><a class="gd-l" href="child-of-destiny.html">Meet the children’s programme{GO}</a></p></div>
 <div class="gd-pay"><h3>Give by M-Pesa</h3><dl>{row("M-Pesa PayBill", g["mpesa_paybill"], "PayBill")}{row("Account Number", g["mpesa_account"], "account number")}</dl>
  <h4>Or use this PayBill</h4><dl class="gd-two">{row("M-Pesa PayBill", g["second_paybill"], "PayBill")}{row("Account Number", g["second_account"], "account number")}</dl>
  <ol><li><span>Open M-Pesa and choose <span class="nw">Lipa na M-Pesa</span>, then Pay Bill.</span></li><li>Enter one PayBill, then the account number shown with it. Each PayBill has its own account number.</li><li>Enter the amount. Check the name M-Pesa shows you before you enter your PIN.</li></ol><p class="gp-said" role="status"></p></div>
 <div class="gd-chq"><h3>Give by Cheque</h3><p>Write the cheque to</p><p class="gd-to">{e(g["cheque"])}</p></div>
</section>"""


def render(C):
    CT = C["contact"]
    ph, tel = e(CT["phone"]), "tel:" + e(CT["phone"].replace(" ", ""))
    times = "".join(f'<li><b>{e(s["time"])}</b><span>{e(s["name"])}</span></li>' for s in C["services"]["items"] if s["day"] == "Sunday")
    ways = [("in-person", "person", "In person", "On a Sunday"), ("mobile", "phone", "M-Pesa", "From your phone"), ("office", "call", "Through the office", "Speak to us")]
    tabs = "".join(f'<button type="button" role="tab" id="gt-{k}" aria-controls="{k}" aria-selected="{"false" if i else "true"}"{" tabindex=-1" if i else ""}><span class="gp-plate">{ico(c)}</span><b>{t}</b><small>{s}</small></button>'
                   for i, (k, c, t, s) in enumerate(ways))
    pic = lambda f, a, b, w, h, alt, pos: f'<img src="{V}{f}-{a}.webp" srcset="{V}{f}-{a}.webp {a}w, {V}{f}-{b}.webp {b}w" sizes="(max-width:760px) 92vw, 28vw" alt="{alt}" width="{w}" height="{h}" style="object-position:{pos}" loading="lazy" decoding="async">'
    hope = [("Worship", "worship", "Sunday services and worship ministry.", "arms-tall", 520, 900, 1330, "A woman worships with her arms raised", "50% 26%"),
            ("Outreach", "outreach", "Reaching Nakuru and beyond.", "world-tall", 560, 1105, 1360, "Members gather around the LCC mobile stage during outreach", "50% 58%"),
            ("Discipleship", "discipleship", "Teaching, equipping and growing in faith.", "notes", 700, 1300, 742, "Members read their Bibles and take notes", "42% 50%")]
    hp = "".join(f'<li><img src="{J}{f}-{a}.webp" srcset="{J}{f}-{a}.webp {a}w, {J}{f}-{b}.webp {b}w" sizes="(max-width:760px) 100vw, 46vw" alt="{alt}" width="{b}" height="{h}" style="object-position:{pos}" loading="lazy" decoding="async"><div>{ico(c)}<h3>{n}</h3><p>{d}</p></div></li>' for n, c, d, f, a, b, h, alt, pos in hope)
    return f"""<div class="gp">
<section class="gp-top" aria-labelledby="gp-h">
 <figure><img src="{J}courtyard-1400.webp" srcset="{J}courtyard-700.webp 700w, {J}courtyard-1400.webp 1400w" sizes="(max-width:760px) 118vw, 62vw" alt="Two women and a young man talk across a serving table in the church courtyard" width="1400" height="933" fetchpriority="high"></figure>
 <svg class="gp-arc" viewBox="0 0 900 640" aria-hidden="true" focusable="false"><path pathLength="1" d="M0 640V250A250 250 0 0 1 250 0H900"/><path pathLength="1" d="M34 640V262A228 228 0 0 1 262 34H900"/></svg>
 <div class="gp-say"><p class="gp-k">Giving and generosity</p><h1 id="gp-h">Generosity is an act of <em>worship.</em></h1><p>Giving is an expression of generosity, worship and participation in the work of the church.</p><p class="gp-two"><a class="gp-b" href="#ways">See how to give</a><a class="gp-l" href="#child-of-destiny">Give to Child of Destiny</a></p></div>
</section>
<section class="gp-ways" id="ways" aria-labelledby="gp-w" data-gp>
 <h2 id="gp-w">How would you like to give?</h2>
 <div class="gp-tabs" role="tablist" aria-label="Ways to give">{tabs}</div>
 <div class="gp-how">
  <div role="tabpanel" id="in-person" aria-labelledby="gt-in-person">{pic("w-one", 800, 1900, 1900, 1267, "The congregation stands together in worship at Life Celebration Centre", "50% 50%")}
   <div><h3>Give during any of our Sunday services.</h3><ul class="gp-times">{times}</ul><ol><li>Come on a Sunday.</li><li>Join us for worship.</li><li>Give your tithes and offerings during the service.</li></ol><p class="gp-at">{e(CT["street"])}, {e(CT["city"])}</p><p><a class="gp-b" href="visit.html">Plan your visit</a></p></div></div>
  <div role="tabpanel" id="mobile" aria-labelledby="gt-mobile"><svg class="gp-draw" viewBox="0 0 380 460" aria-hidden="true" focusable="false"><circle cx="190" cy="210" r="150"/><circle cx="190" cy="210" r="104"/><rect x="118" y="70" width="144" height="300" rx="22"/><path d="M168 344h44M118 108h144M118 318h144"/><path class="t" d="m154 212 26 26 48-54"/></svg>
   {mpesa(C)}</div>
  <div role="tabpanel" id="office" aria-labelledby="gt-office">{pic("d-ushers", 700, 1400, 1400, 933, "A woman gives her details to two members seated at a church desk", "50% 40%")}
   <div><h3>Talk to the church office.</h3><p>Call to confirm giving details or to ask for help. The office can also help with pledges, projects and receipts.</p><p class="gp-tel"><a href="{tel}">{ph}</a></p><p class="gp-two"><a class="gp-b" href="{tel}">Call the church office</a><button type="button" class="gp-l" data-gcopy="{ph}">Copy number</button></p><p class="gp-said" role="status"></p></div></div>
 </div>
</section>
{destiny(C)}
<section class="gp-safe" aria-labelledby="gp-s">
 <svg viewBox="0 0 420 480" aria-hidden="true" focusable="false"><path pathLength="1" d="M210 14C268 58 330 76 402 78V230C402 340 326 424 210 466C94 424 18 340 18 230V78C90 76 152 58 210 14Z"/><path pathLength="1" d="M210 58C262 94 312 108 362 111V230C362 318 302 386 210 423C118 386 58 318 58 230V111C108 108 158 94 210 58Z"/><path class="t" pathLength="1" d="m136 238 52 52 98-110"/></svg>
 <div><h2 id="gp-s">Give with confidence.</h2><p class="gp-big">Only give through verified details.</p><p>LCC publishes its giving numbers on this website, in its own printed brochure and from the church office. If someone sends you a different number claiming to be LCC, please call the office to confirm before sending money.</p></div>
 <div class="gp-call"><p>Church office</p><p class="gp-tel"><a href="{tel}">{ph}</a></p><p><a class="gp-b" href="{tel}">Confirm with the office</a></p></div>
</section>
<section class="gp-hope" aria-labelledby="gp-f"><h2 id="gp-f">Together, we build <em>hope.</em></h2><ul>{hp}</ul></section>
<section class="gp-end" aria-labelledby="gp-e">
 <div><h2 id="gp-e">Your hands can make a <em>difference.</em></h2><p>Generosity isn’t only money. Serve with us: ask at the welcome desk on Sunday, or tell us where you’d like to serve. Come as you are.</p><p class="gp-two"><a class="gp-b" href="contact.html#message">Send us a message</a><a class="gp-l" href="visit.html">Plan your visit{GO}</a></p></div>
 <figure><img src="{V}d-serve-700.webp" srcset="{V}d-serve-700.webp 700w, {V}d-serve-1500.webp 1500w" sizes="(max-width:760px) 100vw, 56vw" alt="Women serve food together at a church meal" width="1500" height="975" loading="lazy" decoding="async"></figure>
</section>
</div>"""


if __name__ == "__main__":
    s = (ROOT / "give.html").read_text(encoding="utf-8")
    new = numbers([("M-Pesa Paybill", "OFFICIAL NUMBER", "OFFICIAL ACCOUNT")])
    s, n = re.subn(r'<div class="gp-mp".*?</div>', lambda m: new, s, count=1, flags=re.S)
    assert n == 1, "the M-Pesa panel is already set, or give.html is not built"
    s = s.replace("<head>", '<head><base href="../../"><meta name="robots" content="noindex">', 1).replace("<body>", '<body><p style="margin:0;padding:10px;background:#FFC94D;color:#000;text-align:center;font:600 15px sans-serif">Development preview. These are not payment details.</p>', 1)
    s = s.replace('data-cms="giving"', "").replace('href="#', 'href="research/give-page/preview-mpesa.html#')
    (ROOT / "research/give-page/preview-mpesa.html").write_text(s, encoding="utf-8", newline="\n")
    print("preview written")
