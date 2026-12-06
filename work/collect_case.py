#!/usr/bin/env python3
"""Assemble one submission case (evidence + claims) per brand."""
import json, os, re, sys, html, datetime, hashlib, subprocess
import requests, urllib3
urllib3.disable_warnings()

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session(); S.headers["user-agent"] = UA
os.makedirs("work/cases", exist_ok=True)
JST = datetime.timezone(datetime.timedelta(hours=7))

LEGAL_PAT = [
    ("Lisensi / sertifikasi", r"(PAGCOR|BMM\s*Testlabs|Malta Gaming|Curacao|iTech\s*Labs|lisensi[a-z ]{0,30})"),
    ("Batas usia 18+", r"(18\+|18 tahun|usia 18)"),
    ("Syarat & ketentuan", r"(syarat\s*(&|dan)\s*ketentuan|terms\s*(of|&)\s*service)"),
    ("Kebijakan privasi", r"(kebijakan privasi|privacy policy)"),
    ("Kontak resmi", r"(live\s*chat|whatsapp|telegram|customer\s*service|cs\s*24)"),
    ("Hak cipta / entitas", r"(©|copyright|all rights reserved)"),
]
JUDOL_PAT = [
    ("Kata kunci promosi", r"(slot\s*gacor|gacor|maxwin|scatter|jackpot|bonus\s*new\s*member)"),
    ("RTP", r"(RTP\s*(live|slot)?[^.]{0,40})"),
    ("Deposit / WD", r"(deposit[^.]{0,40}|withdraw[^.]{0,30}|\bWD\b[^.]{0,30})"),
    ("Minimal transaksi", r"(minimal\s*deposit[^.]{0,40}|min(imal)?\s*(depo|wd)[^.]{0,30})"),
    ("Pasaran togel", r"(pasaran[^.]{0,60}|singapore|hongkong|sydney)"),
    ("Provider", r"(pragmatic\s*play|pg\s*soft|habanero|joker|spadegaming|slot88)"),
    ("Kasino / sportsbook", r"(live\s*kasino|kasino|casino|sportsbook|judi\s*bola)"),
]


def get(u, timeout=25):
    try:
        return S.get(u, timeout=timeout, verify=False, allow_redirects=True)
    except Exception:
        return None


def text_of(raw):
    t = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[ \t\r\f\v]+", " ", html.unescape(t))
    return re.sub(r"\n\s*\n+", "\n", t)


def find_quotes(txt, pats, limit=1):
    out = []
    for label, pat in pats:
        m = re.search(pat, txt, re.I)
        if m:
            a = max(0, m.start() - 45)
            b = min(len(txt), m.end() + 70)
            out.append((label, re.sub(r"\s+", " ", txt[a:b]).strip()))
    return out


def linkalt_candidates(dom):
    cands = ["/link-alternatif", "/link-alternatif.html", "/alternatif", "/link-alternatif/",
             "/link", "/mirror", "/linkalternatif"]
    return [f"https://{dom}{c}" for c in cands]


def find_linkalt(dom, home_raw):
    """Find a page listing >=2 sibling domains."""
    for u in linkalt_candidates(dom):
        r = get(u)
        if r is None or r.status_code != 200 or len(r.text) < 500:
            continue
        doms = set(re.findall(r"\b([a-z0-9][a-z0-9\-]{2,40}\.(?:com|net|org|id|co|xyz|site|vip|link|live|cc|bet|asia|info|online|store|fun|top|win|me|in|app|club|pro|lol|one|today|biz|tv|gg|im))\b",
                              r.text, re.I))
        doms = {d.lower() for d in doms if d.lower() != dom}
        if len(doms) >= 2:
            return u, sorted(doms)[:20], r.text
    # fallback: home page links
    doms = set(re.findall(r"\b([a-z0-9][a-z0-9\-]{2,40}\.(?:com|net|org|id|co|xyz|site|vip|link|live|cc|bet|asia|info|online|store|fun|top|win|me|in|app|club|pro|lol|one|today|biz|tv|gg|im))\b",
                          home_raw, re.I))
    doms = {d.lower() for d in doms if d.lower() != dom}
    brandish = {d for d in doms if re.match(r"^[a-z]+[0-9]*[-.]", d) or True}
    if len(doms) >= 2:
        return None, sorted(doms)[:20], None
    return None, [], None


def build_case(brand, seed, members, cluster_id):
    en = json.load(open("work/enriched.json")).get(seed, {})
    inf = json.load(open("work/infra.json")).get(seed, {})
    rd = json.load(open("work/rdap.json")) if os.path.exists("work/rdap.json") else {}
    r = get(f"https://{seed}/")
    if r is None:
        raise SystemExit(f"seed unreachable: {seed}")
    raw, txt = r.text, text_of(r.text)
    hdr = "\n".join(f"{k}: {v}" for k, v in r.headers.items() if k.lower() in
                    ("server", "date", "content-type", "cf-ray", "cache-control", "vary",
                     "x-powered-by", "strict-transport-security", "alt-svc", "nel"))
    hdr = f"GET https://{seed}/ HTTP/1.1  →  {r.status_code} {r.reason}\n{hdr}"
    dns_a = inf.get("a", [])
    dns_ns = inf.get("ns", [])
    cert = inf.get("cert", {})
    rdap = rd.get(seed, {})
    pay_url, pay_doms, pay_raw = None, [], None
    linkalt_url, linkalt_doms, linkalt_raw = find_linkalt(seed, raw)
    return {
        "brand": brand, "seed": seed, "members": members, "cluster_id": cluster_id,
        "status": r.status_code, "title": en.get("title", ""), "desc": en.get("desc", ""),
        "text_len": len(txt), "headers_raw": hdr, "dns_a": dns_a, "dns_ns": dns_ns,
        "cert": cert, "rdap": rdap, "infra": inf, "enriched": en,
        "judol_rows": find_quotes(txt, JUDOL_PAT),
        "legal_rows": find_quotes(txt, LEGAL_PAT),
        "linkalt_url": linkalt_url, "linkalt_doms": linkalt_doms,
        "text_home": txt[:30000], "fetched_at": datetime.datetime.now(JST).isoformat(timespec="seconds"),
        "sha256": hashlib.sha256(raw.encode("utf-8", "ignore")).hexdigest(),
    }


if __name__ == "__main__":
    brand, seed = sys.argv[1], sys.argv[2]
    members = sys.argv[3].split(",") if len(sys.argv) > 3 else [seed]
    c = build_case(brand, seed, members, "CL-" + hashlib.md5(brand.encode()).hexdigest()[:5].upper())
    json.dump(c, open(f"work/cases/{brand}.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in c.items() if k not in ("text_home", "enriched", "infra")},
                     indent=1, ensure_ascii=False)[:2200])
