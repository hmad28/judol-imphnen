#!/usr/bin/env python3
"""Probe every resolved candidate domain: status, title, judol signals, trackers, subpage links."""
import json, re, sys, concurrent.futures as cf
import requests, urllib3
urllib3.disable_warnings()

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

KW = ["slot gacor", "gacor", "rtp", "maxwin", "deposit", "withdraw", "wd ", "bonus",
      "togel", "pasaran", "4d", "judi", "bandar", "scatter", "pragmatic", "pg soft",
      "habanero", "live casino", "sportsbook", "jackpot", "putaran", "saldo",
      "link alternatif", "situs resmi", "daftar", "minimal deposit", "provider"]

SUBPAGES = ["/deposit", "/daftar", "/register", "/login", "/rtp", "/link-alternatif",
            "/alternatif", "/promosi", "/promo", "/bonus", "/togel", "/slot"]

S = requests.Session()
S.headers.update({"user-agent": UA, "accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                  "accept-language": "id-ID,id;q=0.9,en;q=0.8"})

def probe(dom):
    out = {"domain": dom}
    urls = [f"https://{dom}/", f"http://{dom}/"]
    for u in urls:
        try:
            r = S.get(u, timeout=25, verify=False, allow_redirects=True)
        except Exception as e:
            out.setdefault("err", str(e)[:80])
            continue
        raw = r.text[:400000]
        low = raw.lower()
        title = ""
        m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
        if m:
            title = re.sub(r"\s+", " ", m.group(1)).strip()[:160]
        hits = [k for k in KW if k in low]
        trackers = sorted(set(re.findall(r"\bG-[A-Z0-9]{6,12}\b", raw)))
        gtm = sorted(set(re.findall(r"\bGTM-[A-Z0-9]{5,9}\b", raw)))
        adsense = sorted(set(re.findall(r"ca-pub-\d{10,20}", raw)))
        pixel = sorted(set(re.findall(r"fbq\(['\"]init['\"],\s*['\"](\d{10,20})", raw)))
        btid = sorted(set(re.findall(r"business_platform_id['\"]?\s*[:=]\s*['\"]?(\d{10,20})", raw)))
        icon = re.findall(r'<link[^>]+rel=["\'][^"\']*icon[^"\']*["\'][^>]*href=["\']([^"\']+)', raw, re.I)
        links = sorted(set(re.findall(r'href=["\'](/[a-z0-9\-_/]{2,30})["\']', low)))
        hit_pages = [p for p in SUBPAGES if p in links] or \
                    [p for p in links if any(k in p for k in ("depo", "daftar", "rtp", "altern", "promo", "bonus"))][:8]
        out.update({
            "status": r.status_code, "final_url": r.url, "server": r.headers.get("server", ""),
            "cf_ray": r.headers.get("cf-ray", ""), "len": len(raw), "title": title,
            "score": len(hits), "hits": hits[:18], "ga": trackers[:4], "gtm": gtm[:3],
            "adsense": adsense[:3], "pixel": (pixel or btid)[:3],
            "icon": icon[:2], "subpages": hit_pages[:10],
        })
        if r.status_code < 400 and len(raw) > 1500:
            break
    out.setdefault("score", 0)
    return out

def main():
    res = json.load(open("work/resolved.json"))
    doms = sorted({d for _, d, _ in res})
    print(f"probing {len(doms)} domains", file=sys.stderr)
    out = []
    with cf.ThreadPoolExecutor(max_workers=20) as ex:
        for r in ex.map(probe, doms):
            out.append(r)
    out.sort(key=lambda x: (-x.get("score", 0), x["domain"]))
    json.dump(out, open("work/sites.json", "w"), indent=1)
    live = [o for o in out if o.get("status", 0) < 400 and o.get("score", 0) >= 4]
    print(f"live+judol-ish: {len(live)} / {len(doms)}")
    for o in live[:45]:
        print(f'{o["score"]:2d} {o["status"]} {o["domain"]:26s} {o["title"][:58]}')

if __name__ == "__main__":
    main()
