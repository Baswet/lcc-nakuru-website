#!/usr/bin/env python3
"""Checks a built copy of the site before it may go live. Usage: python tools/check_site.py [folder]
Stops the release when a page, link, picture, style or script is missing, a page lost its shared parts, or a payment number differs."""
import html.parser, json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
SHELL = {"404.html", "gallery.html", "thursday-class.html"}  # the error page and two forwarding pages
SUPPORT = ["we-care.html", "care-ministry.html", "tabitha-cornelius-store.html", "rehabilitation-programme.html"]
bad = []
DEVOTIONS = {d["id"] for d in json.loads((ROOT / "data/devotions.json").read_text(encoding="utf-8"))}


class Page(html.parser.HTMLParser):
    def __init__(s):
        super().__init__(); s.ids, s.links, s.files, s.h1 = [], [], [], 0

    def handle_starttag(s, tag, attrs):
        a = dict(attrs)
        if a.get("id"): s.ids.append(a["id"])
        if tag == "h1": s.h1 += 1
        if tag == "a" and a.get("href"): s.links.append(a["href"])
        if tag in ("img", "script", "source", "video", "iframe") and a.get("src"): s.files.append(a["src"])
        if tag == "link" and a.get("rel") in ("stylesheet", "icon", "preload") and a.get("href"): s.files.append(a["href"])
        for k in ("srcset", "imagesrcset"):
            if a.get(k): s.files += [x.split()[0] for x in a[k].split(", ") if x.strip()]


pages = {}
for f in sorted(ROOT.glob("*.html")):
    p = Page(); p.text = f.read_text(encoding="utf-8"); p.feed(p.text); pages[f.name] = p
local = lambda u: u and not re.match(r"[a-z][a-z0-9+.-]*:|//", u, re.I)
for n, p in pages.items():
    if n == "404.html": continue
    for u in p.files:
        if local(u) and not (ROOT / urllib.parse.unquote(u.split("?")[0].split("#")[0]).lstrip("/")).is_file(): bad.append(f"{n}: missing file {u}")
    for u in p.links:
        if not local(u): continue
        path, _, frag = u.partition("#"); path = urllib.parse.unquote(path.split("?")[0]) or n
        if path in ("./", "/"): path = "index.html"
        if path.startswith(("online-church", "admin", "api")): continue
        if re.fullmatch(r"devotion-[a-z0-9-]+\.html", path):  # served by devotion.php from the store
            if path[9:-5] not in DEVOTIONS: bad.append(f"{n}: no such devotion {u}")
            continue
        if not (ROOT / path.lstrip("/")).exists(): bad.append(f"{n}: dead link {u}")
        elif frag and path in pages and path not in SHELL and frag not in pages[path].ids and "=" not in frag: bad.append(f"{n}: no such place {u}")
    if n in SHELL: continue
    if p.h1 != 1: bad.append(f"{n}: {p.h1} main headings")
    if 'assets/css/nav.css' not in p.text or "Send a prayer request" not in p.text: bad.append(f"{n}: menu or footer missing")
    dup = {i for i in p.ids if p.ids.count(i) > 1}
    if dup: bad.append(f"{n}: repeated ids {sorted(dup)[:4]}")
for n in SUPPORT:
    want = ["247247", "TABITHA STORE"] if n == "tabitha-cornelius-store.html" else ["247247", "868989"]
    got = re.findall(r'<dd><b>([^<]+)</b>', pages[n].text) if n in pages else []
    if got != want or pages[n].text.count(f'data-cp="{want[0]}"') != 1 or pages[n].text.count(f'data-cp="{want[1]}"') != 1: bad.append(f"{n}: payment numbers are {got}")
cod = pages["child-of-destiny.html"].text
if re.findall(r"<dd><b>([^<]+)</b>", cod) != ["522533", "8041076", "*522#", "*844#"] or re.search(r"247247|722722|868989|882784|[Cc]heque|Tithes", cod): bad.append("child-of-destiny.html: payment details are not the approved ones")
tv = pages["truth-tv.html"].text
if re.findall(r'data-tcopy="([^"]+)"', tv) != ["972901", "TRUTH – YOUR NAME"] or re.findall(r"</span><strong>([^<]+)</strong><button", tv) != ["972901", "TRUTH – YOUR NAME"]: bad.append("truth-tv.html: the giving details are not the supplied Paybill and account number")
if any("972901" in x.text for m, x in pages.items() if m != "truth-tv.html"): bad.append("the Truth TV Paybill is on another page")
if len(pages) < 50: bad.append(f"only {len(pages)} pages")
json.loads((ROOT / "data/content.json").read_text(encoding="utf-8"))
print(f"{len(pages)} pages checked, {len(bad)} problems"); print("\n".join(bad[:60])); sys.exit(bool(bad))
