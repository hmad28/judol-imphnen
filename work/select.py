#!/usr/bin/env python3
"""Pick seed + cluster per brand, with per-domain signal evidence."""
import json, re
from collections import defaultdict

BRANDS = """BET2SLOT NUSABET HOKBET ORIBET SUPRASLOT TOYOSLOT EZEBET PURISLOT ASTONBET
AGENT855 ALADINCASH AON888 AONCASH GOODBOLA LIGA855 SLOTKING69 BANDAR55 INTERWIN
IDOLA188 IBET44 MABOSBET MAHA168 BETBERRY DEPO168 DEPOXITO MABOSWAY USERSLOT
VIRTUSPLAY HOBI188 ICONWIN BOLA99 ROYALSLOT TOGEL86""".split()

en = json.load(open("work/enriched.json"))
inf = json.load(open("work/infra.json"))
sites = {s["domain"]: s for s in json.load(open("work/sites.json"))}
col = {c["domain"]: c for c in json.load(open("work/collected.json"))}

fav_i = defaultdict(set); trk_i = defaultdict(set); host_i = defaultdict(set)
ip_i = defaultdict(set); ns_i = defaultdict(set)
for d, v in en.items():
    if v.get("favicon"):
        fav_i[v["favicon"]["mmh3"]].add(d)
    for t in v.get("ga", []) + v.get("gtm", []) + v.get("adsense", []) + v.get("pixel", []):
        trk_i[t].add(d)
    for h in v.get("asset_hosts", []):
        if not re.search(r"(google|gstatic|jsdelivr|cloudflare|ampproject|samsung|teepublic|fontawesome|unpkg|bootstrapcdn|jquery|facebook|youtube|w3\.org)", h):
            host_i[h].add(d)
for d, v in inf.items():
    for a in v.get("a", []):
        ip_i[a].add(d)
    if v.get("ns"):
        ns_i[tuple(sorted(v["ns"]))].add(d)

def signals(d):
    s = {}
    v = en.get(d, {})
    f = (v.get("favicon") or {}).get("mmh3")
    if f is not None and len(fav_i[f]) > 1:
        s["favicon"] = {"value": f, "shared_with": sorted(fav_i[f] - {d})[:6]}
    for t in v.get("ga", []) + v.get("gtm", []) + v.get("adsense", []) + v.get("pixel", []):
        if len(trk_i[t]) > 1:
            s.setdefault("tracker", {"value": [], "shared_with": []})
            s["tracker"]["value"].append(t)
            s["tracker"]["shared_with"] = sorted(set(s["tracker"]["shared_with"]) | (trk_i[t] - {d}))[:6]
    for h in v.get("asset_hosts", []):
        if not re.search(r"(google|gstatic|jsdelivr|cloudflare|ampproject|samsung|teepublic|fontawesome|unpkg|bootstrapcdn|jquery|facebook|youtube|w3\.org)", h):
            if len(host_i[h]) > 1:
                s.setdefault("asset_host", {"value": [], "shared_with": []})
                s["asset_host"]["value"].append(h)
                s["asset_host"]["shared_with"] = sorted(set(s["asset_host"]["shared_with"]) | (host_i[h] - {d}))[:6]
    ii = inf.get(d, {})
    ips = [a for a in ii.get("a", []) if len(ip_i[a]) > 1]
    if ips:
        s["ip"] = {"value": ips[:3], "shared_with": sorted({x for a in ips for x in ip_i[a] - {d}})[:6]}
    if ii.get("ns") and len(ns_i[tuple(sorted(ii["ns"]))]) > 1:
        s["ns"] = {"value": ii["ns"][:2],
                   "shared_with": sorted(set(ns_i[tuple(sorted(ii["ns"]))]) - {d})[:6]}
    return s

plan = {}
for b in BRANDS:
    doms = [d for d in col if d.startswith(b.lower()) and col[d].get("status") == 200]
    if not doms:
        plan[b] = {"seed": None, "members": [], "note": "no live domain"}
        continue
    scored = []
    for d in doms:
        v = en.get(d, {})
        sc = 0
        if b.lower() in (v.get("title", "") + " " + v.get("desc", "")).lower():
            sc += 3
        if col.get(d, {}).get("pay_score", 0) >= 3:
            sc += 2
        if v.get("ga") or v.get("gtm") or v.get("adsense") or v.get("pixel"):
            sc += 2
        if len(v.get("judol", [])) >= 8:
            sc += 2
        if v.get("has_linkalt"):
            sc += 1
        name = b.lower()
        if d == name + ".com":
            sc += 4
        elif d in (name + ".id", name + ".co"):
            sc += 3
        elif d in (name + ".net", name + ".org"):
            sc += 2
        sc += min(3, len(signals(d)))
        scored.append((sc, d))
    scored.sort(reverse=True)
    seed = scored[0][1]
    # cluster members: same brand + at least one documented signal, or brand-matching live domain
    mem = []
    for d in sorted(doms, key=lambda x: x):
        s = signals(d)
        if s:
            mem.append({"domain": d, "signals": s})
    if not mem:
        mem = [{"domain": d, "signals": {}} for d in doms]
    plan[b] = {"seed": seed, "score": scored[0][0], "members": mem,
               "n_members": len(mem), "all_live": sorted(doms)}

json.dump(plan, open("work/plan.json", "w"), indent=1, ensure_ascii=False)
for b in BRANDS:
    p = plan[b]
    print(f'{b:11s} seed={str(p["seed"]):22s} members={p.get("n_members",0):2d} live={len(p.get("all_live",[])):2d}')
