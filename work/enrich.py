#!/usr/bin/env python3
"""Enrich: asset hosts, trackers, favicon hash, mirror lists, legal text per domain."""
import json, re, sys, html, hashlib, base64, os, concurrent.futures as cf
from urllib.parse import urlparse
import requests, urllib3
urllib3.disable_warnings()
import mmh3

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session(); S.headers.update({"user-agent": UA, "accept-language": "id-ID,id;q=0.9"})
os.makedirs("work/html", exist_ok=True)

LEGAL = ["lisensi", "license", "pagcor", "bmm", "18+", "syarat", "ketentuan", "terms",
         "privacy", "kebijakan privasi", "copyright", "hak cipta", "resmi", "berlisensi"]
JUDOL = ["slot", "gacor", "rtp", "deposit", "withdraw", "wd", "bonus", "togel",
         "pasaran", "maxwin", "jackpot", "casino", "kasino", "sportsbook", "scatter"]


def favicon_hash(dom, raw):
    urls = re.findall(r'<link[^>]+rel=["\'][^"\']*icon[^"\']*["\'][^>]*>', raw, re.I)
    cand = []
    for tag in urls[:3]:
        m = re.search(r'href=["\']([^"\']+)["\']', tag)
        if m:
            u = m.group(1)
            if u.startswith("//"):
                u = "https:" + u
            elif u.startswith("/"):
                u = f"https://{dom}{u}"
            elif not u.startswith("http"):
                u = f"https://{dom}/{u}"
            cand.append(u)
    cand.append(f"https://{dom}/favicon.ico")
    for u in cand[:4]:
        try:
            r = S.get(u, timeout=12, verify=False)
            if r.status_code == 200 and len(r.content) > 60:
                return {"url": u, "mmh3": mmh3.hash(base64.encodebytes(r.content)),
                        "sha": hashlib.sha256(r.content).hexdigest()[:24], "size": len(r.content)}
        except Exception:
            continue
    return {}


def one(dom):
    out = {"domain": dom}
    try:
        r = S.get(f"https://{dom}/", timeout=25, verify=False)
    except Exception as e:
        out["err"] = str(e)[:60]
        return out
    raw = r.text
    open(f"work/html/{dom}.html", "w", encoding="utf-8", errors="ignore").write(raw[:600000])
    out["status"] = r.status_code
    out["server"] = r.headers.get("server", "")
    out["powered"] = r.headers.get("x-powered-by", "")
    out["cf_ray"] = r.headers.get("cf-ray", "")
    title = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    out["title"] = html.unescape(re.sub(r"\s+", " ", title.group(1)).strip())[:160] if title else ""
    desc = re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\']([^"\']+)', raw, re.I)
    out["desc"] = html.unescape(desc.group(1))[:240] if desc else ""
    hosts = re.findall(r'(?:src|href|data-src|srcset)=["\'](?:https?:)?//([a-z0-9.\-]+\.[a-z]{2,12})', raw, re.I)
    hosts = [h.lower() for h in hosts if dom not in h and not h.endswith("." + dom)]
    from collections import Counter
    out["asset_hosts"] = [h for h, c in Counter(hosts).most_common(6)]
    out["ga"] = sorted(set(re.findall(r"\bG-[A-Z0-9]{6,12}\b", raw)))[:6]
    out["gtm"] = sorted(set(re.findall(r"\bGTM-[A-Z0-9]{5,9}\b", raw)))[:4]
    out["adsense"] = sorted(set(re.findall(r"ca-pub-\d{10,20}", raw)))[:4]
    out["pixel"] = sorted(set(re.findall(r"fbq\(\s*['\"]init['\"]\s*,\s*['\"](\d{10,20})", raw)))[:4]
    out["tiktok"] = sorted(set(re.findall(r"['\"](C[A-Z0-9]{19,24})['\"]", raw)))[:3]
    txt = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", html.unescape(txt))
    low = txt.lower()
    out["judol"] = [k for k in JUDOL if k in low]
    out["legal"] = [k for k in LEGAL if k in low]
    # mirror candidates: domain strings in raw that are not asset hosts
    doms = set(re.findall(r"\b((?:[a-z0-9][a-z0-9\-]{1,40}\.)(?:com|net|org|id|co|xyz|site|vip|link|live|cc|bet|asia|info|online|store|fun|top|win|me|in|app|club|pro|lol|one|today|biz|tv|gg|im)\b)", raw, re.I))
    doms = {d.lower() for d in doms}
    out["mirrors"] = sorted(d for d in doms if d != dom and d not in out["asset_hosts"])[:30]
    out["favicon"] = favicon_hash(dom, raw)
    out["has_linkalt"] = bool(re.search(r"link\s*alternatif|alternatif", low))
    return out


def main():
    col = json.load(open("work/collected.json"))
    doms = [c["domain"] for c in col if c.get("status") == 200]
    print(f"enrich {len(doms)}", file=sys.stderr)
    out = {}
    with cf.ThreadPoolExecutor(max_workers=18) as ex:
        for i, r in enumerate(ex.map(one, doms)):
            out[r["domain"]] = r
            if i % 40 == 0:
                print(f"  {i}", file=sys.stderr)
    json.dump(out, open("work/enriched.json", "w"), indent=1, ensure_ascii=False)
    print("done", len(out))


if __name__ == "__main__":
    main()
