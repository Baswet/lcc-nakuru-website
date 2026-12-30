"""We-Care, the welfare ministry: we-care.html.

Checked against the ministry's own brochure (WE CARE BROCHURE-3.pdf, received 29 December 2026).
Exact fees, amounts and qualifying rules appear only when wecare.terms_confirmed is true in data/content.json, because
the brochure is undated and the church must say they are still current. What is brochure wording and what is ours: research/CONTENT-REGISTER.md. Launch: Sunday 7 December 2025.
"""
import html
import support
from departments_page import img, GO

e = lambda s: html.escape(str(s), quote=True)
DESC = "We-Care is the welfare ministry of Life Celebration Centre, Nakuru. Empowered by Love; Serving as One. How church members stand with each other in every season."


def render(C):
    CT = C["contact"]
    phil = [("Christ-Centred Service", "Serving from love and obedience to God."), ("Dignity and Respect", "Every member is valued and honoured."), ("Stewardship", "Resources are handled transparently."), ("Empowerment Over Dependency", "Building strong, self-reliant members."), ("Unity in Christ", "Carrying one another’s burdens as one family.")]
    ring = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in phil)
    ok = C.get("wecare", {}).get("terms_confirmed")
    seasons = [("Loss", "of a member, or of a husband, wife, parent or child"), ("Hospital", "when an admission lasts more than 72 hours" if ok else "when a member is admitted and cannot go home"), ("Hardship", "among the registered youth of the church"), ("Weddings", "when registered members marry in church"), ("Graduation", "with a bachelor’s degree or above" if ok else "when years of university study are honoured")]
    help_ = "Support ranges from KSh 10,000 to KSh 50,000, depending on the category." if ok else "The welfare team will gladly explain what support looks like in each of these."
    why = ["Strengthen the church family through practical love and compassion.", "Provide support during emergencies, loss, sickness or hardship.", "Promote unity, fellowship and mutual care.", "Mobilise sustainable funding for member support."]
    member = [("Who can join", "LCC members aged 18 and above" if ok else "Adult members of LCC"), ("To register", "KSh 500, once" if ok else "A registration fee, paid once"), ("Every month", "KSh 200" if ok else "A modest contribution")]
    return f"""<div class="sv sv-wk">
<section class="wk-hero" aria-labelledby="h"><h1 id="h"><span class="wk-we">We</span><span class="wk-dash">-</span><span class="wk-care">Care</span></h1>
 <p class="wk-motto">Empowered by Love;<br>Serving as One.</p>
 <p class="wk-mean"><b>We</b> is all of us. <b>Care</b> is looking out for the person beside you. That is how the name was explained when Rev. Elijah Mwangi introduced it to the church.</p></section>
<section class="wk-what"><h2>Care is at the heart of family</h2><div><p class="dq-lead">LCC We-Care Welfare Group is the official welfare ministry of Life Celebration Centre, Nakuru. It exists so that no member of the church family has to face a hard day, or enjoy a good one, alone.</p><p>It is non-political and non-profit, and it looks to the spiritual, emotional, social and physical welfare of its registered members. It was launched and dedicated at the Thanksgiving Service on 7 December 2025.</p></div></section>
<section class="wk-vision" aria-labelledby="v"><figure>{img("w-women", "Two women hold hands and talk in the church courtyard", "100vw", pos="50% 30%")}</figure><div class="wk-v"><h2 id="v">Our vision</h2><p>A restored, thriving church family where every member is cared for, valued and supported in the love of Christ.</p></div>
 <div class="wk-m"><h2>Our mission</h2><p>To demonstrate Christ’s love through acts of care, compassion, empowerment and support for LCC congregational members.</p></div></section>
<section class="wk-ring" aria-labelledby="p" data-in><svg viewBox="0 0 700 700" aria-hidden="true"><path class="a" d="M350 30A320 320 0 1 1 118 130"/><path class="b" d="M350 74A276 276 0 1 1 150 160"/></svg><div class="wk-rt"><h2 id="p">What holds us together</h2></div><ol>{ring}</ol></section>
<section class="wk-why"><figure>{img("w-table", "Church members share food around a long table with a red checked cloth", "(max-width:760px) 100vw, 60vw")}</figure><div><h2>Why <span class="wk-nb">We-Care</span> exists</h2><ol>{"".join(f"<li>{w}</li>" for w in why)}</ol></div></section>
<section class="wk-when" aria-labelledby="w" data-in><h2 id="w">For the hard days, and the good ones</h2><ul>{"".join(f"<li><b>{a}</b> <span>{b}</span></li>" for a, b in seasons)}</ul><p class="dq-lead">{help_}</p></section>
<section class="wk-acts" data-in><blockquote><p>Bear ye one another’s burdens, and so fulfil the law of Christ.</p><cite>Galatians 6:2, KJV</cite></blockquote><figure>{img("w-arms", "Two men embrace warmly beside a car at the church", "(max-width:760px) 100vw, 40vw", pos="50% 30%")}</figure></section>
<section class="wk-op" aria-labelledby="o"><div><h2 id="o">Where and how it works</h2><p class="dq-lead">We-Care works within Life Celebration Centre, under the oversight of the Lead Pastor and Church Council.</p><p>Every church group has members on the Welfare Team, and the Executive Committee is drawn from it.</p></div>
 <div class="wk-nest"><b>Lead Pastor and Church Council</b><p>Give oversight</p><div><b>Welfare Team</b><p>Members representing all church groups</p><div><b>Executive Committee</b><p>Drawn from the Welfare Team</p></div></div></div></section>
<section class="wk-join" aria-labelledby="j"><div><h2 id="j">Become a member</h2></div><div><p class="dq-lead">If LCC is your church, there is a place for you here.</p>
 <dl class="wk-mem">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in member)}</dl>
 <p>To register, or if you are going through something now, call or speak to someone at church. What you tell us stays with the people who need to know.</p>
 <p class="sv-act"><a class="btn btn-clay" href="tel:{e(CT['phone_intl'])}">Call {e(CT['phone'])}</a><a class="sv-go" href="contact.html">Contact the church office {GO}</a></p><p class="dq-small">Deliverance Church LCC, General Kariba Street, {e(CT['city'])} · {e(CT['postal'])}</p></div></section>
{support.wecare()}
</div>"""
