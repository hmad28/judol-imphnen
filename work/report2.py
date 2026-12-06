import json, sys
from collections import defaultdict
en = json.load(open("work/enriched.json"))
print("enriched", len(en))
# how many have link-alt mentions + how many share tracker/asset/favicon
sh = defaultdict(list)
for d, v in en.items():
    if v.get("favicon", {}).get("mmh3") is not None:
        sh[("fav", v["favicon"]["mmh3"])].append(d)
    for t in v.get("ga", []) + v.get("gtm", []) + v.get("adsense", []) + v.get("pixel", []):
        sh[("trk", t)].append(d)
    for h in v.get("asset_hosts", [])[:3]:
        sh[("host", h)].append(d)
groups = [(k, v) for k, v in sh.items() if len(v) > 1]
print("shared-signal groups:", len(groups))
for k, v in sorted(groups, key=lambda x: -len(x[1]))[:15]:
    print(f"  {k[0]}:{str(k[1])[:38]:38s} n={len(v):2d} {v[:6]}")
alt = [d for d, v in en.items() if v.get("has_linkalt")]
print("has 'alternatif' text:", len(alt))
tracked = [d for d, v in en.items() if v.get("ga") or v.get("gtm") or v.get("adsense") or v.get("pixel")]
print("with tracker:", len(tracked))
