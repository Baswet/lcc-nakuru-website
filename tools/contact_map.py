"""Draws assets/img/contact/kariba-street-map.svg from OpenStreetMap data (ODbL; credit shown on the page).
Usage: python tools/contact_map.py osm.json   (api/0.6/map.json export around the church)"""
import json, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CX, CY, CHURCH = 36.0690460, -0.2976368, 488136925   # church building outline in OpenStreetMap
W, H, M = 1440, 900, 1.55                            # px size, px per metre
d = json.load(open(sys.argv[1], encoding="utf8"))["elements"]
N = {x["id"]: (x["lon"], x["lat"]) for x in d if x["type"] == "node"}
def xy(n):
    lo, la = N[n]
    return W * .56 + (lo - CX) * 111320 * math.cos(math.radians(CY)) * M, H * .5 - (la - CY) * 110574 * M
width = {"secondary": 17, "tertiary": 14, "unclassified": 9, "residential": 7, "service": 4, "footway": 2, "path": 2}
roads, builds, church, labels = {}, [], "", {}
for x in d:
    if x["type"] != "way" or any(n not in N for n in x["nodes"]): continue
    t = x.get("tags", {}); p = [xy(n) for n in x["nodes"]]
    if not any(-60 < a < W + 60 and -60 < b < H + 60 for a, b in p): continue
    path = "M" + "L".join(f"{a:.0f} {b:.0f}" for a, b in p)
    if x["id"] == CHURCH: church = path + "Z"
    elif t.get("highway") in width:
        roads.setdefault(t["highway"], []).append(path)
        if t.get("name"): labels.setdefault(t["name"], []).extend((a, b) for a, b in p if 0 < a < W and 0 < b < H)
    elif "building" in t: builds.append(path + "Z")
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="#24338A"/><path fill="#2E3F9C" d="{"".join(builds)}"/>']
for k in ("path", "footway", "service", "residential", "unclassified", "tertiary", "secondary"):
    if k in roads: out.append(f'<path fill="none" stroke="{"#AEBBF2" if k in ("tertiary", "secondary") else "#7385D2"}" stroke-width="{width[k]}" stroke-linecap="round" stroke-linejoin="round" d="{"".join(roads[k])}"/>')
out.append(f'<path fill="#EE283B" stroke="#fff" stroke-width="5" stroke-linejoin="round" d="{church}"/></svg>')
o = ROOT / "assets/img/contact"; o.mkdir(exist_ok=True)
(o / "kariba-street-map.svg").write_text("".join(out), encoding="utf8", newline="\n")
print(len("".join(out)), len(builds))
for k, v in labels.items():
    if v: v.sort(); print(k, [(round(a / W * 100), round(b / H * 100)) for a, b in (v[0], v[len(v) // 2], v[-1])])
