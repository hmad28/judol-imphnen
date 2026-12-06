import json, os, shutil
from pypdf import PdfReader

W = "work"; OUT = "submit"
m = json.load(open(f"{W}/manifest.json", encoding="utf-8"))
rows = sorted(m["rendered"], key=lambda r: -r["points"])
lines = ["# Urutan upload (poin tertinggi dulu)",
         "# format: BRAND | seed | poin | claims.json | dossier.pdf | gambar p4/p7"]
bad = []
for r in rows:
    b = r["brand"]
    d = os.path.dirname(r["pdf"])
    shutil.copy(f"{d}/claims.json", f"{OUT}/{b}_claims.json")
    shutil.copy(r["pdf"], f"{OUT}/{b}_dossier.pdf")
    rd = PdfReader(r["pdf"])

    def n_img(page):
        xo = page.get("/Resources", {}).get("/XObject", {})
        return sum(1 for k in xo if xo[k].get("/Subtype") == "/Image")

    p4, p7 = n_img(rd.pages[3]), n_img(rd.pages[6])
    if p4 == 0 or p7 == 0:
        bad.append((b, p4, p7))
    lines.append(f'{b} | {r["seed"]} | {r["points"]} | {os.path.abspath(OUT + "/" + b + "_claims.json")} | '
                 f'{os.path.abspath(OUT + "/" + b + "_dossier.pdf")} | p4={p4} p7={p7}')
open(f"{OUT}/INDEX.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("paket", len(rows), "| halaman tanpa gambar:", bad)
print("\n".join(lines[2:]))
