"""The four "support by M-Pesa" sections: We-Care, Care Ministry, the Tabitha and Cornelius Store and the Rehabilitation programme.

The church approved these numbers in writing on 29 December 2026 for all four (research/briefs/2026-12-29-giving-sections.md).
They are kept here once, so the four pages can never disagree. They are not the numbers for tithes or general giving.
Styles: assets/css/support.css. Copy buttons: assets/js/serve.js. Record and picture sources: research/giving/REPORT.md.
"""
from departments_page import img

BUSINESS, ACCOUNT = "247247", "868989"
CSS = '\n<link rel="stylesheet" href="assets/css/support.css">'
SHARED = "We-Care and LCC’s outreach ministries share this Paybill and account number."


def pic(stem, w1, w2, w, h, alt, sizes):
    p = f"assets/img/serve/{stem}-"
    return f'<img src="{p}{w2}.webp" srcset="{p}{w1}.webp {w1}w, {p}{w2}.webp {w2}w" sizes="{sizes}" width="{w}" height="{h}" alt="{alt}" loading="lazy" decoding="async">'


def num(label, value, cls=""):
    return (f'<div class="sp-n{" " + cls if cls else ""}"><dt>{label}</dt><dd><b>{value}</b>'
            f'<button type="button" class="sp-copy" data-cp="{value}" hidden><span>Copy</span><span class="sr-only"> {label.lower()} {value}</span></button></dd></div>')


def nums(a="", b="", account=ACCOUNT, business=BUSINESS):
    return f'<dl class="sp-nums">{num("Business No.", business, a)}{num("Account No.", account, b)}</dl>'


def steps(cls="", account=ACCOUNT, business=BUSINESS):
    s = ["Open M-Pesa on your phone.", "Select <b>Lipa na M-Pesa</b>.", "Select <b>Pay Bill</b>.", f"Enter Business Number <b>{business}</b>.", f"Enter Account Number <b>{account}</b>.", "Enter the amount you wish to give.", "Check the details, then confirm."]
    return f'<ol class="sp-steps{" " + cls if cls else ""}">{"".join(f"<li>{x}</li>" for x in s)}</ol>'.replace('M-Pesa', '<span class="sp-nb">M-Pesa</span>')


SAY = '<p class="sr-only" role="status" data-cp-say></p>'


def wecare():
    """Two joined rings, one number in each: we, and care."""
    return f"""<section class="sp sp-we" id="support" aria-labelledby="sp-h"><div class="sp-t"><h2 id="sp-h">Together, we make <em>care</em> possible</h2><p class="dq-lead">Your generosity helps us stand with members of our church family through difficult moments, celebrate important milestones and show the love of Christ through practical support.</p>
 <details class="sp-more"><summary class="btn btn-clay">Support We-Care</summary><h3>How to give by M-Pesa</h3>{steps()}</details></div>
 <div class="sp-rings"><p class="sp-cap">LCC WeCare Welfare · M-Pesa Paybill</p>{nums()}</div>{SAY}</section>"""


def care():
    """Four friends carry the mat of Mark 2; the numbers are on it."""
    who = [("w-arms", "Two men embrace beside a car at the church", "50% 12%"), ("o-embrace", "Two women greet each other with a hug", "46% 22%"), ("o-friends", "Two women laugh together over tea", "28% 30%"), ("w-women", "Two women hold hands and talk", "70% 25%")]
    return f"""<section class="sp sp-mat" id="support" aria-labelledby="sp-h"><div class="sp-t"><h2 id="sp-h">A little care can carry someone <em>a long way</em></h2><p class="dq-lead">Your generosity helps make practical care possible, bringing encouragement, support and compassion to members of our community.</p></div>
 <div class="sp-cloth"><svg viewBox="0 0 1000 400" preserveAspectRatio="none" aria-hidden="true"><path fill="#B81526" d="M0 0Q500 46 1000 0Q972 200 1000 400Q500 354 0 400Q28 200 0 0Z"/><path fill="none" stroke="#FFC94D" stroke-width="9" d="M92 8Q116 200 92 392M908 8Q884 200 908 392"/><path fill="none" stroke="#F5E3CB" stroke-width="3" d="M112 10Q136 200 112 390M888 10Q864 200 888 390"/></svg>
  {"".join(f'<span class="sp-f f{i}">{img(a, b, "(max-width:760px) 26vw, 190px", pos=p)}</span>' for i, (a, b, p) in enumerate(who, 1))}<p class="sp-cap">LCC Community Outreach Support · M-Pesa Paybill</p>{nums()}</div>
 <h3 class="sr-only">How to give by M-Pesa</h3>{steps("sp-row")}<p class="sp-note">{SHARED}</p>{SAY}</section>"""


STORE_BUSINESS = "882784"  # church correction, 1 Jan 2027: the Store's own Business Number, not the shared 247247
STORE_ACCOUNT = "TABITHA STORE"
STORE_NOTE = "The Store uses LCC’s Paybill, 882784, with its own account name above."


def store():
    """The rail in the photograph runs on across the page; two garment labels hang from it."""
    return f"""<section class="sp sp-rail" id="support" aria-labelledby="sp-h">
 <figure>{pic("s-rail", 600, 1169, 1169, 2100, "Clean shirts in green, rose and ochre hang on a rail", "(max-width:760px) 100vw, 39vw")}</figure>
 <div class="sp-t"><h2 id="sp-h">Give what you can. <em>Change what you can.</em></h2><p class="dq-lead">Every act of generosity can help provide practical support and make essential resources available to people who need them.</p></div>
 <div class="sp-hang">{nums(account=STORE_ACCOUNT, business=STORE_BUSINESS, b="store-acct")}<div class="sp-how"><h3>Give by <span class="sp-nb">M-Pesa</span> Paybill</h3>{steps(account=STORE_ACCOUNT, business=STORE_BUSINESS)}</div></div><p class="sp-note">{STORE_NOTE}</p>{SAY}</section>"""


def recovery():
    """A door stands open on a morning road."""
    return f"""<section class="sp sp-door" id="support" aria-labelledby="sp-h"><div class="sp-way"><i class="sp-spill" aria-hidden="true"></i><figure>{pic("r-road", 600, 1200, 1100, 1467, "A person walks along a quiet road towards the rising sun", "(max-width:760px) 70vw, 32vw")}</figure><i class="sp-leaf" aria-hidden="true"></i></div>
 <div class="sp-t"><h2 id="sp-h">Help make another beginning <em>possible</em></h2><p class="dq-lead">Your support helps us champion recovery, encourage personal restoration and create opportunities for people to rebuild their lives.</p>
 <h3>M-Pesa Paybill</h3>{nums()}{steps()}<p class="sp-note">{SHARED}</p></div>{SAY}</section>"""
