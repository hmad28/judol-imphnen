#!/usr/bin/env python3
"""Build per-brand operator cluster from collected pages + infra fingerprints."""
import json, re, sys
from collections import defaultdict, Counter

BRANDS = """BET2SLOT NUSABET HOKBET ORIBET SUPRASLOT TOYOSLOT EZEBET PURISLOT ASTONBET
AGENT855 ALADINCASH AON888 AONCASH GOODBOLA LIGA855 SLOTKING69 BANDAR55 INTERWIN
IDOLA188 IBET44 MABOSBET MAHA168 BETBERRY DEPO168 DEPOXITO MABOSWAY USERSLOT
VIRTUSPLAY HOBI188 ICONWIN BOLA99 ROYALSLOT TOGEL86""".split()

col = {c["domain"]: c for c in json.load(open("work/collected.json"))}
inf = json.load(open("work/infra.json"))
sites = {s["domain"]: s for s in json.load(open("work/sites.json"))}

# shared-signal index
san_index = defaultdict(set)
ip_index = defaultdict(set)
ns_index = defaultdict(set)
fav_index = defaultdict(set)
trk_index = defaultdict(set)
for d, v in inf.items():
    for s in v["cert"].get("san", []):
        san_index[s.lower()].add(d)
    for a in v["a"]:
        ip_index[a].add(d)
    if v["ns"]:
        ns_index[tuple(sorted(v["ns"]))].add(d)
    f = v["favicon"].get("mmh3")
    if f is not None:
        fav_index[f].add(d)
    s = sites.get(d, {})
    for k in ("ga", "gtm", "adsense", "pixel"):
        for t in s.get(k) or []:
            trk_index[t].add(d)

def classes(d):
    """independent signal classes shared with another domain of the same brand"""
    out = {}
    v = inf.get(d, {})
    f = v.get("favicon", {}).get("mmh3")
    if f is not None and len(fav_index[f]) > 1:
        out["favicon"] = sorted(fav_index[f])[:12]
    hits = [s for s in v.get("cert", {}).get("san", []) if len(san_index[s.lower()]) > 1]
    if hits:
        out["cert_san"] = hits[:8]
    s = sites.get(d, {})
    tids = (s.get("ga") or []) + (s.get("gtm") or []) + (s.get("adsense") or []) + (s.get("pixel") or [])
    if tids:
        out["tracker"] = tids[:6]
    if v.get("ns") and len(ns_index[tuple(sorted(v["ns"]))]) > 1:
        out["ns"] = v["ns"][:3]
    ips = [a for a in v.get("a", []) if len(ip_index[a]) > 1]
    if ips:
        out["ip"] = ips[:4]
    return out

def brand_of(d):
    for b in BRANDS:
        if d.startswith(b.lower()):
            return b
    return None

res = {}
for b in BRANDS:
    doms = [d for d in col if d.startswith(b.lower())]
    rows = []
    for d in doms:
        c = col[d]
        cl = classes(d)
        txt = ""
        p = f"work/pages/{d}.txt"
        try:
            txt = open(p, encoding="utf-8", errors="ignore").read()[:200000]
        except Exception:
            pass
        rows.append({
            "domain": d, "status": c.get("status"), "pay_score": c.get("pay_score", 0),
            "pay_url": c.get("pay_url"), "classes": cl, "nclass": len(cl),
            "title": (sites.get(d, {}) or {}).get("title", "")[:110],
            "textlen": len(txt),
            "brand_in_title": b.title() in (sites.get(d, {}) or {}).get("title", ""),
        })
    rows.sort(key=lambda r: (-r["nclass"], -r["pay_score"], -r["textlen"]))
    res[b] = rows

json.dump(res, open("work/brands.json", "w"), indent=1, ensure_ascii=False)
for b in BRANDS:
    rows = res[b]
    good = [r for r in rows if r["nclass"] >= 2]
    top = rows[0] if rows else None
    if not top:
        print(f"{b:11s} NO DATA")
        continue
    print(f'{b:11s} n={len(rows):2d} multi-sig={len(good):2d} | top={top["domain"]:22s} cls={list(top["classes"])} pay={top["pay_score"]} | {top["title"][:50]}')
