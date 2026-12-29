"""Momentum: a community pictured as a round table. The hero is the real table seen from above, ringed by seats, one of them open;
the same open seat closes the page beside the form. Every photograph shows a group at LCC. The dinner photographs come from an
album the client supplied (April 2025): caption them as an LCC dinner, never as members of Momentum, and never in dating language.
Record: research/momentum/RECORD.md
"""
import html, math

e = lambda s: html.escape(str(s), quote=True)
M = "assets/img/momentum/"
CSS = '\n<link rel="stylesheet" href="assets/css/momentum.css">'


def pic(path, a, b, h, alt, sizes, eager=False, pos="", cls=""):
    p = path if "/" in path else M + path
    return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{p}-{b}.webp" srcset="{p}-{a}.webp {a}w, {p}-{b}.webp {b}w" sizes="{sizes}" width="{b}" height="{h}" alt="{e(alt)}"'
            f'{f" style={chr(34)}object-position:{pos}{chr(34)}" if pos else ""}{" fetchpriority=high" if eager else " loading=lazy"} decoding="async">')


def ring(open_at=2):
    """Eight seats round a table; one is left open."""
    s = ""
    for i in range(8):
        a, b = math.radians(i * 45 - 90 + 5), math.radians(i * 45 - 90 + 40)
        p = lambda t: f"{500 + 480 * math.cos(t):.1f} {500 + 480 * math.sin(t):.1f}"
        s += f'<path{" class=o" if i == open_at else ""} d="M{p(a)}A480 480 0 0 1 {p(b)}"/>'
    return f'<svg class="mt-ring" viewBox="0 0 1000 1000" aria-hidden="true">{s}</svg>'


WORDS = [("Scripture", "Open the Bible with adults who bring real questions to it.", pic("assets/img/loop-journey/notes", 700, 1300, 739, "Adults sit in rows, writing notes from an open Bible", "(max-width:760px) 100vw, 54vw", pos="40% 50%")),
         ("Prayer", "Bring the life you are living now, and whatever comes next.", pic("assets/img/pray/bowed", 800, 1900, 1203, "Men and women stand side by side with heads bowed in prayer", "(max-width:760px) 100vw, 54vw", pos="60% 40%")),
         ("Friendship", "Be known by name, and missed when you are away.", pic("p-talk", 640, 1200, 800, "Three women share a table, listening, one of them smiling", "(max-width:760px) 100vw, 54vw", pos="70% 50%")),
         ("Encouragement", "Let someone stand with you, then stand with someone else.", pic("assets/img/serve/o-pray", 800, 1900, 1177, "A group prays together, hands resting on one another’s shoulders", "(max-width:760px) 100vw, 54vw", pos="50% 45%")),
         ("Growing together", "Put your experience to work in the church and beyond it.", pic("p-gather", 800, 1400, 933, "Tables of adults listen as a speaker stands among them", "(max-width:760px) 100vw, 54vw", pos="50% 50%"))]
TABLES = ["Save someone a chair.", "Ask how the week really went.", "Stay for the answer."]


def page(C, crumbs, ask_form):
    CT = C["contact"]
    big = '<span aria-hidden="true">Momentum</span>'
    tables = "".join(f'<li><button type="button" aria-pressed="{"true" if i == 0 else "false"}">{t}</button></li>' for i, t in enumerate(TABLES))
    words = "".join(f'<li><button type="button" aria-pressed="{"true" if i == 0 else "false"}"><b>{w}</b><span>{t}</span></button></li>' for i, (w, t, _) in enumerate(WORDS))
    hall = lambda alt, c: pic("hall", 960, 1900, 1267, alt, "(max-width:760px) 200vw, 100vw", cls=c)
    return f"""<div class="sv sv-mo mt">
<section class="mt-hero" aria-labelledby="h">{crumbs("Momentum")}
 <div class="mt-in"><p class="mt-life">Life is better <em>together.</em></p><p class="dq-lead">A community for adults aged 31 and above who are not married. Friendship, Scripture and prayer for the life you are living now.</p><p class="sv-act"><a class="btn btn-clay" href="#ask">Ask about Momentum</a></p></div>
 <div class="mt-round mt-seats">{ring()}</div><h1 id="h" class="mt-big">Momentum</h1>
 <div class="mt-round"><div class="mt-disc">{pic("round", 700, 1300, 1300, "Four people share a meal and talk at a round table, seen from above. One red chair is empty.", "(max-width:760px) 90vw, 54vw", eager=True)}<div class="mt-big mt-over" aria-hidden="true">{big}</div></div></div></section>
<section class="mt-now" aria-labelledby="n"><div><h2 id="n">Your life is not a <em>waiting room.</em></h2><p class="dq-lead">There is work to do well, people to love, a God to know, and a church that needs what you carry.</p><p>Momentum gives that its own space in the LCC family: friendship with people at the same stage, Scripture for the life you are living now, and prayer for whatever comes next.</p></div>
 <figure data-in>{pic("p-friends", 800, 1500, 1000, "Four friends eat and talk around a table with flowers", "(max-width:760px) 100vw, 54vw")}</figure></section>
<section class="mt-hall" aria-labelledby="t" data-pick data-on="0"><div class="mt-room"><div>{hall("The hall from above, with friends gathered at white round tables", "")}{hall("", "lit")}</div></div>
 <div class="mt-say"><h2 id="t">Around the table</h2><ul>{tables}</ul></div></section>
<section class="mt-plates" aria-labelledby="pl"><figure class="a" data-in>{pic("p-company", 800, 1600, 1067, "Friends eat together at one table, with more full tables behind them", "(max-width:760px) 100vw, 60vw")}</figure><figure class="b" data-in>{pic("p-shared", 640, 1200, 800, "A table of friends shares a meal, with flowers and water between them", "(max-width:760px) 84vw, 38vw")}</figure>
 <div><h2 id="pl">Pull up a chair.</h2><p>Good food, an honest question and time to listen. Friendship often begins there, long before anyone calls it fellowship.</p><p class="mt-cap">Photographs from an LCC dinner, April 2025.</p></div></section>
<section class="mt-faith" aria-labelledby="f" data-pick data-on="0"><h2 id="f">What we grow in, <em>side by side</em></h2><div class="mt-see">{"".join(w[2] for w in WORDS)}</div><ul>{words}</ul></section>
<section class="mo-word" aria-labelledby="v" data-in><h2 id="v" class="sr-only">Isaiah 40:31</h2><svg viewBox="0 0 1440 640" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M0 612C480 604 960 520 1440 330"/></svg>
 <p class="w">They that wait upon the Lord shall renew their strength;</p><p class="a">they shall <b>mount up</b> with wings as eagles;</p><p class="b">they shall <b>run,</b> and not be weary;</p><p class="c">and they shall <b>walk,</b> and not faint.</p><cite>Isaiah 40:31, KJV</cite></section>
<section class="mt-more" aria-labelledby="mo"><h2 id="mo">A whole life, <em>shared.</em></h2><p class="s">Sunday in the courtyard. An evening in the hall. Ordinary days are richer in good company.</p>
 <figure class="a" data-in>{pic("assets/img/serve/w-table", 800, 1700, 1098, "People gather round a courtyard table as food is served", "(max-width:760px) 100vw, 58vw")}</figure><figure class="b" data-in>{pic("assets/img/loop-journey/courtyard", 700, 1400, 933, "Three people talk over a table of food in the church courtyard", "(max-width:760px) 62vw, 34vw")}</figure><figure class="c" data-in>{pic("assets/img/serve/d-thanks", 800, 1900, 1266, "A crowd lifts its hands and smiles during worship", "(max-width:760px) 92vw, 50vw")}</figure></section>
<section class="mt-ask" id="ask" aria-labelledby="a">{ring()}<div class="mt-seat"><h2 id="a">There is a seat for <em>you.</em></h2><p class="dq-lead">Start a conversation.</p><p>Ask when Momentum next meets, or simply say hello. You do not need to explain your story to belong here.</p><p><a href="tel:{e(CT['phone_intl'])}">{e(CT['phone'])}</a></p></div>{ask_form(["momentum"], "a", "Send my message", ("self", "serve", "other"), msg="Your message")}</section>
</div>"""
