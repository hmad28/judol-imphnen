#!/usr/bin/env python3
"""Audit generated packages: claims vs PDF pages, JSON sanity, cluster consistency."""
import glob, json, os, re, sys
import pypdf

EXPECT = {
    "EVID_BASIC": ["Screenshot 01", "screenshot"],
    "EVID_ACTIVE": ["GET https://"],
    "EVID_KEYWORD": ["Kata kunci", "kata kunci"],
    "EVID_FINGERPRINT": ["Registrar"],
    "LINK_ALT": ["mirror", "alternatif"],
    "KLASTER_SIG1": ["Domain", "sinyal"],
    "KLASTER_SIG2": ["kelas sinyal", "Kelas sinyal"],
    "KLASTER_3": ["Domain", "klaster"],
    "KLASTER_10": ["Domain", "klaster"],
    "KLASTER_DOSSIER": ["Registrar", "Dibuat"],
    "PAY_MAP": ["Instrumen"],
    "PAY_BANK": ["Bank"],
    "PAY_EWALLET": ["E-wallet"],
    "PAY_QRIS": ["QRIS"],
    "PAY_VA": ["Virtual"],
    "ADS_NETWORK": ["PIXEL", "ADSENSE"],
    "ADS_AUDIT": ["GA", "GTM", "PIXEL", "ADSENSE"],
    "ADS_STORE": ["GOOGLE PLAY", "play.google"],
    "LEGAL_CLAIM": ["Syarat", "Hak cipta", "Lisensi", "usia"],
    "DEEP_ENV": ["/.env"],
    "DEEP_GIT": ["/.git/config"],
    "DEEP_LOG": ["laravel.log"],
}

rows, issues_all = [], []
for d in sorted(glob.glob("work/final/*/")):
    brand = os.path.basename(os.path.dirname(d))
    cp, pp = os.path.join(d, "claims.json"), os.path.join(d, "dossier.pdf")
    if not (os.path.exists(cp) and os.path.exists(pp)):
        continue
    c = json.load(open(cp, encoding="utf-8"))
    ev = json.load(open(os.path.join(d, "evidence.json"), encoding="utf-8"))
    r = pypdf.PdfReader(pp)
    pages = [(p.extract_text() or "") for p in r.pages]
    issues, points = [], 0
    if len(pages) != 8:
        issues.append(f"pages={len(pages)}")
    if not c.get("ai_used") or "deepseek" not in c["ai_used"][0].lower():
        issues.append("ai_used tidak menyebut deepseek")
    if not re.match(r"2026-12-0[56]T", c.get("found_at", "")):
        issues.append(f"found_at={c.get('found_at')}")
    claimed = {x["item_code"] for x in c["claims"]}
    members = {m["domain"] for m in ev.get("members", [])}
    for x in c["claims"]:
        code, pg = x["item_code"], x["evidence_page"]
        pts = {"EVID_BASIC": 1, "EVID_ACTIVE": 1, "EVID_KEYWORD": 1, "EVID_FINGERPRINT": 1, "LINK_ALT": 2,
               "KLASTER_SIG1": 1, "KLASTER_SIG2": 2, "KLASTER_3": 3, "KLASTER_10": 3, "KLASTER_DOSSIER": 3,
               "LEGAL_CLAIM": 2, "ADS_NETWORK": 3, "ADS_AUDIT": 3, "ADS_STORE": 3,
               "PAY_BANK": 4, "PAY_EWALLET": 4, "PAY_QRIS": 4, "PAY_VA": 4, "PAY_MAP": 4,
               "DEEP_ENV": 3, "DEEP_GIT": 3, "DEEP_LOG": 3}.get(code, 0)
        points += pts
        if not (1 <= pg <= len(pages)):
            issues.append(f"{code}: halaman {pg} di luar rentang")
            continue
        t = pages[pg - 1]
        toks = EXPECT.get(code, [])
        if toks and not any(tok.lower() in t.lower() for tok in toks):
            issues.append(f"{code}: bukti tidak ditemukan di halaman {pg}")
        if len(t) < 250:
            issues.append(f"{code}: halaman {pg} terlalu tipis ({len(t)} char)")
    for dom in c.get("cluster_claim", []):
        if dom not in members:
            issues.append(f"cluster {dom} tidak ada di evidence")
    rows.append(dict(brand=brand, seed=c["seed_domain"], claims=len(c["claims"]), points=points,
                     members=len(members), alt=len(ev.get("alt_doms", [])), issues=issues))
    issues_all += [f"{brand}: {i}" for i in issues]

rows.sort(key=lambda r: -r["points"])
lines = ["| # | Merek | Seed (situs utama) | Klaim | Poin | Anggota klaster | Mirror | Catatan |",
         "|---|-------|--------------------|-------|------|-----------------|--------|---------|"]
for i, r in enumerate(rows, 1):
    lines.append(f"| {i} | {r['brand']} | {r['seed']} | {r['claims']} | {r['points']} | {r['members']} | {r['alt']} | "
                 f"{'; '.join(r['issues']) or 'ok'} |")
open("work/AUDIT.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
print(f"\n{len(rows)} paket, {len(issues_all)} catatan")
json.dump(rows, open("work/audit.json", "w"), indent=1)
