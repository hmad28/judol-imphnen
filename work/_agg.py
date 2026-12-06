import json, os, glob
from pypdf import PdfReader

POINTS = {"EVID_BASIC": 1, "EVID_ACTIVE": 1, "EVID_KEYWORD": 1, "EVID_FINGERPRINT": 1,
          "LINK_ALT": 2, "KLASTER_SIG1": 1, "KLASTER_SIG2": 2, "KLASTER_3": 3,
          "KLASTER_10": 3, "KLASTER_DOSSIER": 3, "LEGAL_CLAIM": 2,
          "ADS_NETWORK": 3, "ADS_AUDIT": 3, "ADS_STORE": 3,
          "PAY_BANK": 4, "PAY_EWALLET": 4, "PAY_QRIS": 4, "PAY_VA": 4, "PAY_MAP": 4,
          "DEEP_ENV": 3, "DEEP_GIT": 3, "DEEP_LOG": 3, "DEEP_SOURCEMAP": 2,
          "DEEP_DIRLIST": 2, "DEEP_SQL": 3}

rows = []
for p in sorted(glob.glob("work/deep/*/claims.json")):
    b = os.path.basename(os.path.dirname(p))
    c = json.load(open(p, encoding="utf-8"))
    pts = sum(POINTS.get(x["item_code"], 0) for x in c["claims"])
    sz = os.path.getsize(p)
    pdf = f"work/deep/{b}/dossier.pdf"
    pg = PdfReader(pdf).get_num_pages() if os.path.exists(pdf) else 0
    mb = os.path.getsize(pdf) / 1048576 if os.path.exists(pdf) else 0
    rows.append((b, pts, len(c["claims"]), len(c.get("cluster_claim") or []), sz, pg, mb))

rows.sort(key=lambda r: -r[1])
print(f"{'BRAND':12}{'PTS':>4}{'CLM':>4}{'CLUS':>5}{'JSON':>7}{'PG':>3}{'MB':>6}")
for b, p, c, cl, sz, pg, mb in rows:
    print(f"{b:12}{p:4}{c:4}{cl:5}{sz:7}{pg:3}{mb:6.1f}")
print("TOTAL", sum(r[1] for r in rows), "brands", len(rows))
print("max json", max(r[4] for r in rows), "max pdf MB", round(max(r[6] for r in rows), 1))
