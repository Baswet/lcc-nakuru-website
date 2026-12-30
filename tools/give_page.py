"""The Give page, "The Art of Generosity": worship first, then the ways to give, then where love goes out.
Styles: tools/give.src.css, compiled into assets/css/give.css. Behaviour: assets/js/give.js. Record: research/giving/RECORD.md.

M-Pesa: numbers appear only when giving.verified is true in data/content.json (assets/js/site.js draws the same panel when the office
confirms them in the admin area; keep numbers() and that function alike). Until then the public page sends people to the office.
The number, account and cheque name come from page 2 of the church's information brochure; approved for publication on 29 December 2026.
Never keep a number in this code. The second PayBill, 247247 with account 722722, was added to this section by church instruction on 29 December 2026. With account 868989 the same PayBill is We-Care welfare, on its own pages.
Child of Destiny carries no payment or cheque details at all (church instruction, 29 December 2026, evening): only a link goes there. The same holds for We-Care, Truth TV and the Store: each keeps its details on its own page.
222111 belongs to a 2025 event.
`python tools/give_page.py` writes research/giving/preview-mpesa.html, a private look at the finished panel with worded placeholders.
"""
import re

from found_pages import GO, ROOT, e


def css():
    s = (ROOT / "tools/give.src.css").read_text(encoding="utf-8")
    s = re.sub(r"\[([\d.]+),([\d.]+)\]", r"max(\1px,calc(\2*var(--u)))", s)
    s = re.sub(r"\[(-?[\d.]+)\]", r"calc(\1*var(--u))", s)
    (ROOT / "assets/css/give.css").write_text(s, encoding="utf-8", newline="\n")


def numbers(rows):
    """rows: (kind, number, account)"""
    li = "".join(f'<dl><div class="n"><dt>{e(k)} number</dt><dd>{e(n)}</dd><dd class="b"><button type="button" data-gcopy="{e(n)}">Copy number<span class="sr-only"> {e(n)}</span></button></dd></div>'
                 f'<div><dt>{"Account number" if a.isdigit() else "Account"}</dt><dd>{e(a)}</dd><dd class="b"><button type="button" data-gcopy="{e(a)}">{"Copy account number" if a.isdigit() else "Copy account"}</button></dd></div></dl>' for k, n, a in rows)
    return (f'<div class="gp-mp is-set" data-cms="giving"><h3>Give your tithes and offerings by M-Pesa.</h3><div class="gp-nos">{li}</div>'
            '<ol><li><span>Open M-Pesa and choose <span class="nw">Lipa na M-Pesa</span>, then Pay Bill.</span></li><li>Enter the PayBill number, then type the account exactly as it is written here.</li><li><span>Enter the amount. Check the name <span class="nw">M-Pesa</span> shows before you confirm.</span></li></ol>'
            '<p class="gp-wel">For welfare giving, please use the <a class="nw" href="we-care.html">We-Care</a> details.</p><p class="gp-said" role="status"></p></div>')


def mpesa(C):
    g, CT = C["giving"], C["contact"]
    if g.get("verified") and g.get("mpesa_paybill"):
        rows = [("M-Pesa PayBill", g["mpesa_paybill"], g["mpesa_account"])]
        if g.get("second_paybill"):
            rows.append(("M-Pesa PayBill", g["second_paybill"], g["second_account"]))
        return numbers(rows)
    return (f'<div class="gp-mp" data-cms="giving"><h3>Ask the office for the official number.</h3><p>Call before you send anything. The church office will tell you the number and the account to use.</p>'
            f'<p class="gp-tel"><a href="tel:{e(CT["phone"].replace(" ", ""))}">{e(CT["phone"])}</a></p>'
            f'<p><a class="gp-b" href="tel:{e(CT["phone"].replace(" ", ""))}">Call for the M-Pesa number</a></p></div>')


def pic(f, a, b, w, h, alt, pos, sizes, first=False):
    return (f'<img src="assets/img/{f}-{a}.webp" srcset="assets/img/{f}-{a}.webp {a}w, assets/img/{f}-{b}.webp {b}w" sizes="{sizes}" alt="{e(alt)}" width="{w}" height="{h}" style="object-position:{pos}" '
            + ('fetchpriority="high">' if first else 'loading="lazy" decoding="async">'))


def render(C):
    CT = C["contact"]
    ph, tel = e(CT["phone"]), "tel:" + e(CT["phone"].replace(" ", ""))
    times = "".join(f'<li><b>{e(s["time"])}</b> {e(s["name"])}</li>' for s in C["services"]["items"] if s["day"] == "Sunday")
    ch = C["giving"].get("cheque")
    # what a gift can be for. The first two are given with the numbers above; the others keep their own details on their own pages.
    towards = [("Tithes", "Given with the church’s own details, above.", "#mobile", "Give a tithe"), ("Offerings", "The same details, or the offering time on a Sunday.", "#mobile", "Give an offering"),
               ("We-Care", "Welfare: members standing with one another.", "we-care.html", "Welfare giving details"), ("Child of Destiny", "Faith, learning, health and talent for children from low-income homes.", "child-of-destiny.html", "Child of Destiny details"),
               ("The Tabitha and Cornelius Store", "Clothes, food and household things for someone who needs them.", "tabitha-cornelius-store.html", "Offer a gift"), ("Truth TV", "Keeping the Truth TV broadcast on air.", "truth-tv.html#keep-on-air", "Truth TV details")]
    tw = "".join(f'<li><a href="{u}"><h3>{n}</h3><p>{d}</p><span>{g}{GO}</span></a></li>' for n, d, u, g in towards)
    # where the church is at work: only ministries that already have a page, with what each photograph shows
    out = [("a", "six/edm-truck", 800, 1900, 1900, 1181, "The LCC mission truck, Missioner One, parked beside roadside shops at dusk", "40% 60%", "Evangelism", "The mission truck, parked by the shops as evening comes.", "department-evangelism.html"),
           ("b", "six/kids-stage", 760, 1500, 1500, 984, "Children sing with raised hands beside their teacher on the church stage", "52% 40%", "Kingdom Kids", "Children leading the church in song.", "kingdom-kids.html"),
           ("c", "cod/present", 800, 1500, 1500, 1000, "A football team in yellow receives a trophy in church", "40% 40%", "Child of Destiny", "A team receives its trophy in church.", "child-of-destiny.html"),
           ("d", "serve/d-serve", 700, 1500, 1500, 980, "Women serve food together at a church meal", "60% 50%", "Care Ministry", "Food on the table, and people around it.", "care-ministry.html")]
    ou = "".join(f'<li class="gp-o{k}"><a href="{u}"><figure>{pic(f, a, b, w, h, alt, pos, "(max-width:760px) 92vw, 50vw")}</figure><h3>{n}</h3><p>{d}</p></a></li>' for k, f, a, b, w, h, alt, pos, n, d, u in out)
    qa = [("How do I give by M-Pesa?", 'Open M-Pesa, choose Lipa na M-Pesa, then Pay Bill. Enter the number and the account shown under <a href="#ways">ways to give</a>, exactly as they are written. Check the name M-Pesa shows before you confirm.'),
          ("Can I give in person?", 'Yes. You can give your tithes and offerings during any of our Sunday services. <a href="visit.html">Plan your visit</a>.')]
    if ch:
        qa.append(("Who do I make a cheque out to?", f"Make your cheque payable to {e(ch)}."))
    qa += [("Can I give to one particular ministry?", 'We-Care, Child of Destiny, the Tabitha and Cornelius Store and Truth TV each have their own giving details on their own page. Please use those, and not the numbers for tithes and offerings. For anything else, ask the church office.'),
           ("Will this website confirm my gift?", 'No. This website does not take payments, and it cannot see them. M-Pesa sends you its own message. If you need a receipt, or want to ask about a gift, call the office on ' + f'<a class="nw" href="{tel}">{ph}</a>.'),
           ("Someone sent me a different number. What should I do?", f'Please don’t send money to it. Call the church office on <a class="nw" href="{tel}">{ph}</a> and ask first.'),
           ("Can I pay by card, or give from outside Kenya?", 'There is no card payment on this website. Please call the church office and ask how best to give from where you are.')]
    fq = "".join(f'<details><summary>{q}<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/><path class="v" d="M12 5v14"/></svg></summary><p>{a}</p></details>' for q, a in qa)
    return f"""<div class="gp">
<section class="gp-top" aria-labelledby="gp-h">
 <figure><img src="assets/img/scenes/hands-raised.webp" alt="A woman in a red jacket lifts her hand in worship, with the congregation around her" width="1800" height="1200" fetchpriority="high"></figure>
 <svg class="gp-ring" viewBox="0 0 1000 1000" aria-hidden="true" focusable="false"><circle cx="500" cy="500" r="499"/></svg>
 <div class="gp-say"><h1 id="gp-h"><span>Giving Is an</span> <span>Expression</span> <span>of <em>Worship.</em></span></h1><p>Your generosity helps us share the love of Christ, serve our community and continue the work God has entrusted to us.</p><p class="gp-two"><a class="gp-b" href="#ways">See the ways to give</a></p></div>
</section>
<section class="gp-why" aria-labelledby="gp-m">
 <h2 id="gp-m">He gave first.</h2>
 <blockquote class="gp-v1"><p>For God so loved the world, that he <em>gave</em> his only begotten Son.</p><cite>John 3:16</cite></blockquote>
 <div class="gp-m"><p>So we give in answer to Him: with thanks, out of what we have, for the sake of someone else.</p><p>What you give is between you and God. No gift buys His blessing, and an empty hand is as welcome here as a full one.</p></div>
 <blockquote class="gp-v2"><p>Every man according as he purposeth in his heart, so let him give; not grudgingly, or of necessity: for God loveth a cheerful giver.</p><cite>2 Corinthians 9:7</cite></blockquote>
 <figure>{pic("serve/w-women", 800, 1800, 1800, 1337, "Two women in white hold hands and talk", "50% 30%", "(max-width:760px) 100vw, 40vw")}</figure>
</section>
<section class="gp-ways" id="ways" aria-labelledby="gp-w" data-gp>
 <h2 id="gp-w">Ways to give</h2>
 <div class="gp-main" id="mobile">{mpesa(C)}</div>
 <div class="gp-else">
  <section id="in-person" aria-labelledby="gp-p"><figure>{pic("serve/w-one", 800, 1900, 1900, 1177, "The congregation stands together in worship at Life Celebration Centre", "50% 50%", "(max-width:760px) 100vw, 45vw")}</figure><div><h3 id="gp-p">On a Sunday</h3><p>Give your tithes and offerings during any of our Sunday services.</p><ul class="gp-times">{times}</ul><p>{e(CT["street"])}, {e(CT["city"])}</p><p><a class="gp-l" href="visit.html">Plan your visit{GO}</a></p></div></section>
  {f'<section id="cheque" aria-labelledby="gp-c"><h3 id="gp-c">By cheque</h3><p>Make your cheque payable to</p><p class="gp-pay">{e(ch)}</p></section>' if ch else ""}
  <section id="office" aria-labelledby="gp-o"><h3 id="gp-o">Through the office</h3><p>Call to confirm giving details or to ask for help. The office can also help with pledges, projects and receipts.</p><p class="gp-tel"><a href="{tel}">{ph}</a></p><p><button type="button" class="gp-l" data-gcopy="{ph}">Copy number</button></p><p class="gp-said" role="status"></p></section>
 </div>
</section>
<section class="gp-for" id="child-of-destiny" aria-labelledby="gp-f"><header><h2 id="gp-f">What will your gift be for?</h2><p>Each part of the church’s work keeps its own giving details. Please use the ones on the page you mean to give to.</p></header><ul>{tw}</ul></section>
<section class="gp-out" aria-labelledby="gp-g"><h2 id="gp-g">Love, <em>going out.</em></h2><p>This is some of the work of Life Celebration Centre. Come and see it, and ask us about it.</p><ul>{ou}</ul></section>
<section class="gp-safe" aria-labelledby="gp-s"><div><h2 id="gp-s">Give with confidence.</h2><p class="gp-big">Only give through verified details.</p></div><div><p>LCC publishes its giving numbers on this website, in its own printed brochure and from the church office. If someone sends you a different number claiming to be LCC, please call the office to confirm before sending money.</p><p class="gp-tel"><a href="{tel}">{ph}</a></p></div></section>
<section class="gp-faq" aria-labelledby="gp-q"><h2 id="gp-q">Questions people ask</h2><div>{fq}</div></section>
<section class="gp-end" aria-labelledby="gp-e">
 <figure>{pic("serve/w-table", 800, 1700, 1700, 1098, "Church members gather around a table of food with a red checked cloth", "50% 40%", "100vw")}</figure>
 <div><h2 id="gp-e">Together, We Make a <em>Difference.</em></h2><p>Thank you for being part of what God is doing through Life Celebration Centre.</p><p class="gp-two"><a class="gp-b" href="#ways">Back to the ways to give</a><a class="gp-l" href="departments.html">Give your time instead{GO}</a></p></div>
</section>
</div>"""


if __name__ == "__main__":
    s = (ROOT / "give.html").read_text(encoding="utf-8")
    new = numbers([("M-Pesa PayBill", "OFFICIAL NUMBER", "OFFICIAL ACCOUNT")])
    s, n = re.subn(r'<div class="gp-mp".*?</div>', lambda m: new, s, count=1, flags=re.S)
    assert n == 1, "the M-Pesa panel is already set, or give.html is not built"
    s = s.replace("<head>", '<head><base href="../../"><meta name="robots" content="noindex">', 1).replace("<body>", '<body><p style="margin:0;padding:10px;background:#FFC94D;color:#000;text-align:center;font:600 15px sans-serif">Development preview. These are not payment details.</p>', 1)
    s = s.replace('data-cms="giving"', "").replace('href="#', 'href="research/giving/preview-mpesa.html#')
    (ROOT / "research/giving/preview-mpesa.html").write_text(s, encoding="utf-8", newline="\n")
    print("preview written")
