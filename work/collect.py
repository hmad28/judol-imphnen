#!/usr/bin/env python3
"""Collect page text + payment evidence for every live candidate domain."""
import json, os, re, sys, html, concurrent.futures as cf
import requests, urllib3
urllib3.disable_warnings()

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BANKS = ["BCA", "MANDIRI", "BNI", "BRI", "CIMB", "PERMATA", "DANAMON", "MAYBANK",
         "BTN", "BTPN", "JENIUS", "JAGO", "SEABANK", "NEO COMMERCE", "BSI", "SYARIAH",
         "PANIN", "OCBC", "UOB", "MUAMALAT", "BJB", "BABEL"]
EW = ["DANA", "OVO", "GOPAY", "GO-PAY", "LINKAJA", "LINK AJA", "SHOPEEPAY", "JENIUS",
      "SAKUKU", "BLU", "ASTRAPAY", "NEO+", "DAGOPAY"]
PAY_PATHS = ["/deposit", "/deposit.html", "/depo", "/daftar", "/promosi", "/promo",
             "/info-rekening.html", "/rekening.html", "/bank.html", "/cara-deposit.html",
             "/konfirmasi.html", "/deposit/", "/panduan.html", "/faq.html"]

S = requests.Session()
S.headers.update({"user-agent": UA, "accept-language": "id-ID,id;q=0.9,en;q=0.8"})
os.makedirs("work/pages", exist_ok=True)


def clean(t):
    t = re.sub(r"<script.*?</script>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t)


def fetch(u):
    try:
        r = S.get(u, timeout=20, verify=False, allow_redirects=True)
        if r.encoding and r.encoding.lower() in ("iso-8859-1",):
            r.encoding = r.apparent_encoding
        return r
    except Exception as e:
        return None


def evidence(text):
    up = text.upper()
    ev = {}
    ev["banks"] = sorted({b for b in BANKS if b in up})
    ev["ewallets"] = sorted({e for e in EW if e in up})
    if "QRIS" in up:
        ev["qris"] = True
    an = re.findall(r"(?:A/N|ATAS\s*NAMA)\s*[:\-]?\s*([A-Za-z0-9 .,&'\-]{3,45})", text, re.I)
    ev["holders"] = [re.sub(r"\s+", " ", a).strip() for a in an[:5]]
    nums = re.findall(r"(?<![\d])(\d{8,16})(?![\d])", text)
    nums = [n for n in nums if not n.startswith("08") and not n.startswith("62")]
    ev["acct_like"] = sorted(set(nums))[:12]
    va = re.findall(r"(?:VA|VIRTUAL ACCOUNT)\D{0,12}(\d{4,})", up)
    ev["va"] = sorted(set(va))[:5]
    return ev


def one(dom):
    rec = {"domain": dom, "texts": {}}
    home = fetch(f"https://{dom}/")
    if home is None:
        return rec | {"status": 0}
    rec["status"] = home.status_code
    rec["final_url"] = home.url
    t = clean(home.text)
    rec["texts"]["home"] = t[:60000]
    rec["bank_home"] = evidence(t)
    # candidate subpages from anchors
    links = set(re.findall(r'href=["\']([^"\']{1,120})["\']', home.text))
    cand = set()
    for l in links:
        ll = l.lower()
        if any(k in ll for k in ("depo", "rekening", "bank", "qris", "panduan", "cara", "promo")):
            if l.startswith("http"):
                cand.add(l)
            elif l.startswith("/"):
                cand.add(f"https://{dom}{l}")
            elif not l.startswith(("#", "javascript", "mailto", "tel")):
                cand.add(f"https://{dom}/{l}")
    for p in PAY_PATHS:
        cand.add(f"https://{dom}{p}")
    best = None
    for u in list(cand)[:9]:
        r = fetch(u)
        if not r or r.status_code != 200 or len(r.text) < 800:
            continue
        tt = clean(r.text)
        ev = evidence(tt)
        score = len(ev["holders"]) * 3 + len(ev["acct_like"]) + len(ev["banks"]) + (2 if ev.get("qris") else 0)
        if best is None or score > best[0]:
            best = (score, u, tt, ev)
        if score >= 6:
            break
    if best:
        rec["pay_url"] = best[1]
        rec["texts"]["pay"] = best[2][:60000]
        rec["bank_pay"] = best[3]
        rec["pay_score"] = best[0]
    else:
        rec["pay_score"] = 0
    with open(f"work/pages/{dom}.txt", "w", encoding="utf-8") as f:
        for k, v in rec["texts"].items():
            f.write(f"\n\n##### {k} #####\n{v}")
    rec.pop("texts")
    return rec


def main():
    sites = json.load(open("work/sites.json"))
    live = [s["domain"] for s in sites if s.get("status", 0) < 400 and s.get("score", 0) >= 4]
    print(f"collecting {len(live)}", file=sys.stderr)
    out = []
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for i, r in enumerate(ex.map(one, live)):
            out.append(r)
            if i % 25 == 0:
                print(f"  {i}/{len(live)}", file=sys.stderr)
    json.dump(out, open("work/collected.json", "w"), indent=1, ensure_ascii=False)
    withpay = [o for o in out if o.get("pay_score", 0) >= 3]
    print(f"with payment evidence: {len(withpay)} / {len(out)}")
    for o in sorted(withpay, key=lambda x: -x["pay_score"])[:25]:
        print(f'  {o["pay_score"]:2d} {o["domain"]:24s} {str(o.get("bank_pay",{}).get("holders"))[:60]} {o.get("pay_url","")[:50]}')


if __name__ == "__main__":
    main()
