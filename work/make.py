#!/usr/bin/env python3
"""Assemble one submission: evidence collection, claims.json, dossier PDF."""
import asyncio, json, os, re, sys, datetime, hashlib, html
import requests, urllib3
from playwright.async_api import async_playwright
sys.path.insert(0, "work")
from doc import Dossier

urllib3.disable_warnings()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session(); S.headers.update({"user-agent": UA, "accept-language": "id-ID,id;q=0.9"})
JST = datetime.timezone(datetime.timedelta(hours=7))
TEAM = "Garuda Null"
CONTACT = "ketua@example.com"
AI = ["deepseek/deepseek-v4.1-flash:uncensored via Netra (api.netraruntime.com)"]

STAMP_JS = """
window.__stamp = () => {
  const d = new Date();
  const el = document.createElement('div');
  el.textContent = 'Hackathon 303  |  ' + location.href + '  |  ' +
    d.toLocaleString('id-ID',{timeZone:'Asia/Jakarta'}) + ' WIB  |  ' + d.toISOString();
  el.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;background:#0b0c0e;'+
    'color:#fff;font:12px/22px monospace;padding:0 10px;height:22px;overflow:hidden';
  document.body.appendChild(el);
};
"""


def get(u, timeout=25):
    try:
        return S.get(u, timeout=timeout, verify=False, allow_redirects=True)
    except Exception:
        return None


def to_text(raw):
    t = re.sub(r"<script.*?</script>", " ", raw, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"[ \t\r\f\v]+", " ", html.unescape(t))
    return re.sub(r"\n\s*\n+", "\n", t)


async def snap(ctx, url, path):
    pg = await ctx.new_page()
    try:
        r = await pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        await pg.wait_for_timeout(4000)
        await pg.evaluate(STAMP_JS)
        await pg.evaluate("window.__stamp()")
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=path, full_page=False)
        txt = await pg.evaluate("document.body.innerText")
        return {"url": url, "status": r.status if r else None, "path": path, "text": txt[:20000]}
    except Exception as e:
        return {"url": url, "error": str(e)[:120]}
    finally:
        await pg.close()


PAY_HINTS = [("/deposit", 0), ("/deposit.html", 0), ("/info-rekening.html", 0), ("/rekening.html", 0),
             ("/konfirmasi.html", 0), ("/cara-deposit.html", 0), ("/bank.html", 0), ("/deposit/", 0),
             ("/panduan.html", 0)]
ALT_HINTS = ["/link-alternatif", "/link-alternatif.html", "/alternatif", "/link-alternatif/",
             "/link", "/mirror", "/linkalternatif", "/link-alternatif-situs"]


def find_pay(seed):
    for p, _ in PAY_HINTS:
        r = get(f"https://{seed}{p}")
        if r is None or r.status_code != 200 or len(r.text) < 800:
            continue
        t = to_text(r.text)
        score = 0
        score += 3 if re.search(r"(a/n|atas\s*nama)", t, re.I) else 0
        score += 1 if re.search(r"\b(BCA|MANDIRI|BNI|BRI|CIMB|PERMATA|DANAMON|BTN)\b", t) else 0
        score += 1 if re.search(r"(QRIS|NMID)", t, re.I) else 0
        score += 1 if re.search(r"\d{8,16}", t) else 0
        if score >= 3:
            return f"https://{seed}{p}", t
    return None, None


def find_alt(seed, raw_home):
    dom_re = re.compile(r"\b([a-z0-9][a-z0-9\-]{2,40}\.(?:com|net|org|id|co|xyz|site|vip|link|live|cc|bet|asia|info|online|store|fun|top|win|me|in|app|club|pro|lol|one|today|biz|tv|gg|im))\b", re.I)
    for p in ALT_HINTS:
        r = get(f"https://{seed}{p}")
        if r is None or r.status_code != 200 or len(r.text) < 500:
            continue
        found = {d.lower() for d in dom_re.findall(r.text)} - {seed}
        found = {d for d in found if not re.search(r"(google|facebook|twitter|instagram|t\.me|whatsapp|cloudflare|gstatic|jsdelivr)", d)}
        if len(found) >= 2:
            return f"https://{seed}{p}", sorted(found)[:20]
    return None, []


def pay_evidence(txt):
    if not txt:
        return {}, []
    rows = []
    kinds = set()
    banks = ["BCA", "MANDIRI", "BNI", "BRI", "CIMB", "PERMATA", "DANAMON", "BTN", "MAYBANK", "JAGO", "BSI"]
    up = txt.upper()
    accts = re.findall(r"(?<![\d])(\d{9,16})(?![\d])", txt)
    for b in banks:
        if re.search(rf"\b{b}\b", up):
            rows.append(("Bank", b, "—", "terpampang di tabel metode/metadata"))
            kinds.add("PAY_BANK")
    for e in ["DANA", "OVO", "GOPAY", "SHOPEEPAY", "LINKAJA", "JENIUS"]:
        if re.search(rf"\b{e}\b", up):
            rows.append(("E-wallet", e, "—", "nomor bisnis / nama merchant"))
            kinds.add("PAY_EWALLET")
    if "QRIS" in up or "NMID" in up:
        m = re.search(r"NMID[^0-9A-Z]{0,6}([A-Z0-9]{8,20})", txt, re.I)
        rows.append(("QRIS", m.group(1) if m else "QRIS ditampilkan / NMID tercantum", "—", "merchant QRIS"))
        kinds.add("PAY_QRIS")
    mva = re.search(r"(?:VA|VIRTUAL ACCOUNT)\D{0,14}(\d{4,})", txt, re.I)
    if mva:
        rows.append(("Virtual Account", mva.group(0)[:40], "—", "prefix menandakan payment gateway"))
        kinds.add("PAY_VA")
    md = re.search(r"(min(?:imal)?\.?\s*(?:deposit|depo|wd|transaksi)[^.\n]{0,40})", txt, re.I)
    if md:
        rows.append(("Minimum", md.group(1).strip()[:60], "—", "batas transaksi"))
    return {"rows": rows, "kinds": kinds, "accts": accts[:6]}


def build(brand):
    plan = json.load(open("work/plan.json"))[brand]
    seed = plan["seed"]
    members = plan["members"]
    inf = json.load(open("work/infra.json")).get(seed, {})
    en = json.load(open("work/enriched.json")).get(seed, {})
    r = get(f"https://{seed}/")
    if r is None:
        raise SystemExit(f"unreachable {seed}")
    raw, txt = r.text, to_text(r.text)
    hdrs = "\n".join(f"{k}: {v}" for k, v in r.headers.items() if k.lower() in
                     ("server", "date", "content-type", "cf-ray", "cache-control", "vary",
                      "x-powered-by", "strict-transport-security", "alt-svc", "nel", "cf-cache-status"))
    headers_raw = f"GET https://{seed}/ HTTP/1.1\nHost: {seed}\n\nHTTP/1.1 {r.status_code} {r.reason}\n{hdrs}"
    pay_url, pay_txt = find_pay(seed)
    alt_url, alt_doms = find_alt(seed, raw)
    return dict(brand=brand, seed=seed, members=members, inf=inf, en=en, raw=raw, txt=txt,
                headers_raw=headers_raw, pay_url=pay_url, pay_txt=pay_txt,
                alt_url=alt_url, alt_doms=alt_doms, status=r.status_code)


async def main(brand):
    d = build(brand)
    seed = d["seed"]
    os.makedirs("work/shots", exist_ok=True)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(user_agent=UA, viewport={"width": 1440, "height": 900},
                                   locale="id-ID", timezone_id="Asia/Jakarta", ignore_https_errors=True)
        home = await snap(ctx, f"https://{seed}/", f"work/shots/{seed}_home.png")
        pay = await snap(ctx, d["pay_url"], f"work/shots/{seed}_pay.png") if d["pay_url"] else None
        alt = await snap(ctx, d["alt_url"], f"work/shots/{seed}_alt.png") if d["alt_url"] else None
        await br.close()
    out = {"brand": brand, "seed": seed, "members": d["members"], "home": home, "pay": pay, "alt": alt,
           "pay_url": d["pay_url"], "alt_url": d["alt_url"], "alt_doms": d["alt_doms"],
           "headers": d["headers_raw"], "inf": d["inf"], "en": d["en"],
           "status": d["status"], "fetched_at": datetime.datetime.now(JST).isoformat(timespec="seconds")}
    json.dump(out, open(f"work/cases/{brand}.json", "w"), indent=1, ensure_ascii=False)
    print(f"{brand}: seed={seed} pay={bool(pay)} alt={bool(alt)} members={len(d['members'])} "
          f"home={home.get('status')}")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
