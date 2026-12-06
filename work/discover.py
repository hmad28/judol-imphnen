#!/usr/bin/env python3
"""Resolve candidate domains for the 33 brand names using DoH (dns.google)."""
import json, sys, concurrent.futures as cf, itertools
import requests

BRANDS = """BET2SLOT NUSABET HOKBET ORIBET SUPRASLOT TOYOSLOT EZEBET PURISLOT ASTONBET
AGENT855 ALADINCASH AON888 AONCASH GOODBOLA LIGA855 SLOTKING69 BANDAR55 INTERWIN
IDOLA188 IBET44 MABOSBET MAHA168 BETBERRY DEPO168 DEPOXITO MABOSWAY USERSLOT
VIRTUSPLAY HOBI188 ICONWIN BOLA99 ROYALSLOT TOGEL86""".split()

TLDS = [".com", ".net", ".org", ".id", ".co", ".xyz", ".site", ".vip", ".link",
        ".live", ".cc", ".bet", ".asia", ".info", ".online", ".store", ".fun",
        ".top", ".win", ".me", ".in", ".app", ".club", ".pro", ".lol", ".one",
        ".today", ".biz", ".tv", ".gg", ".so", ".im", ".de", ".io", ".www"]

S = requests.Session()
S.headers["accept"] = "application/dns-json"

def doh(name, rtype="A"):
    try:
        r = S.get("https://dns.google/resolve",
                  params={"name": name, "type": rtype}, timeout=8)
        j = r.json()
        st = j.get("Status", -1)
        ans = [a["data"] for a in j.get("Answer", []) if a.get("type") in (1, 5)]
        return st, ans
    except Exception as e:
        return -99, []

def probe(args):
    brand, tld = args
    name = brand.lower() + tld
    st, ans = doh(name)
    if st == 0 and ans:
        return (brand, name, ans[:2])
    return None

jobs = list(itertools.product(BRANDS, TLDS))
print(f"probing {len(jobs)} names", file=sys.stderr)
out = []
with cf.ThreadPoolExecutor(max_workers=40) as ex:
    for res in ex.map(probe, jobs):
        if res:
            out.append(res)
            print(res, file=sys.stderr)

json.dump(out, open("work/resolved.json", "w"), indent=1)
print(json.dumps(out, indent=1))
