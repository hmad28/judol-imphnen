import json, re
s = json.load(open("work/deep/BET2SLOT/scan.json", encoding="utf-8"))
for h in ("b2slt898.rest", "bet2arts.website"):
    rec = s["hosts"][h]
    r = rec.get("render") or {}
    html = r.get("html") or ""
    txt = r.get("text") or ""
    print("=" * 70)
    print(h, "render status", r.get("status"), "title", r.get("title"))
    # deposit / payment keywords in full text
    for kw in ["deposit", "depo", "rekening", "bank", "qris", "dana", "ovo", "gopay", "shopeepay",
               "virtual", "va ", "minimal", "e-wallet", "ewallet", "pulsa", "transfer"]:
        if kw in txt.lower():
            i = txt.lower().find(kw)
            print(f"  [{kw}] ...{txt[max(0,i-40):i+80]!r}")
    # trackers in render html
    tr = {
        "ga": re.findall(r"(UA-\d{4,}-\d+|G-[A-Z0-9]{6,})", html),
        "gtm": re.findall(r"(GTM-[A-Z0-9]{4,})", html),
        "fbq": re.findall(r"fbq\s*\(", html),
        "adsense": re.findall(r"(ca-pub-\d{16})", html),
        "pixel": re.findall(r"(connect\.facebook\.net|fbq\(|gtag\()", html),
    }
    print("  trackers_render:", {k: sorted(set(v))[:5] for k, v in tr.items() if v})
    # deposit-ish links
    links = re.findall(r'href=["\']([^"\']+)["\'][^>]*>([^<]{0,40})', html, re.I)
    dep = [(u, t.strip()) for u, t in links if re.search(r"(depo|deposit|daftar|register|login|masuk|isi.?saldo|topup|top.?up)", (u + " " + t), re.I)]
    print("  dep/reg/login links:")
    for u, t in dep[:25]:
        print("     ", u[:90], "|", t[:30])
