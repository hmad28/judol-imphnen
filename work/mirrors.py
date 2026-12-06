#!/usr/bin/env python3
# Ekstrak mirror dari halaman "link alternatif" resmi tiap seed, verifikasi live.
import json, os, re, sys
W = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(W)
os.chdir(ROOT)
sys.path.insert(0, W)
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != W] + [W]
import final as F
import concurrent.futures as cf

D = f"{W}/deep"
BAD = re.compile(r"(google|facebook|instagram|twitter|x\.com|youtube|t\.me|wa\.me|whatsapp|cloudflare|gstatic|"
                 r"jsdelivr|w3\.org|googleapis|bootstrapcdn|fonts|jquery|unpkg|imgur|giphy|schema\.org|"
                 r"apple\.com|adobe|microsoft|doubleclick|google-analytics|googletagmanager|ampproject|"
                 r"googlesyndication|fontawesome|cdnjs|gtm|hotjar|clarity|linkedin|tiktok|telegram)", re.I)
ALT_PATHS = ["/", "/link-alternatif", "/alternatif", "/link", "/mirror", "/login", "/daftar"]

def hosts_from(html, base):
    out = set()
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html or "", re.S | re.I):
        href, text = m.group(1), re.sub(r"<[^>]+>", " ", m.group(2))
        if re.search(r"(alternatif|mirror|link|login|daftar|rtp|slot)", href + " " + text, re.I):
            h = re.sub(r"^https?://", "", href).split("/")[0].lower()
            if h and "." in h and not BAD.search(h):
                out.add(h.lstrip("www."))
    return out

def check(host):
    r = F.get(f"https://{host}/", timeout=12, tries=1)
    if r is None or r.status_code != 200 or len(r.text) < 1500:
        return host, None
    low = r.text.lower()
    kw = sum(low.count(k) for k in ["slot", "deposit", "rtp", "bonus", "togel", "withdraw", "maxwin"])
    if kw < 3:
        return host, None
    return host, {"status": 200, "kw": kw}

out = {}
for brand in sorted(os.listdir(D)):
    p = f"{D}/{brand}/scan.json"
    if not os.path.exists(p):
        continue
    s = json.load(open(p, encoding="utf-8"))
    base = s.get("base") or s.get("seed")
    cand = set()
    for path in ALT_PATHS[:4]:
        r = F.get(f"https://{base}{path}", timeout=15, tries=1)
        if r is not None and r.status_code == 200:
            cand |= hosts_from(r.text, base)
    cand = {h for h in cand if h != base and not h.endswith("." + base)}
    res = {}
    if cand:
        with cf.ThreadPoolExecutor(8) as ex:
            for h, rec in ex.map(check, sorted(cand)[:30]):
                if rec:
                    res[h] = rec
    out[brand] = {"seed": s.get("seed"), "mirrors": res}
    print(f"{brand:12} cand={len(cand):2} live={len(res):2} {', '.join(list(res)[:6])}", flush=True)

json.dump(out, open(f"{W}/mirrors.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
