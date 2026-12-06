
from pypdf import PdfReader
import json
p=r"D:\Projects\judol-imphnen\submit\ASTONBET_dossier.pdf"
r=PdfReader(p)
print("pages",len(r.pages))
for i,pg in enumerate(r.pages,1):
    t=pg.extract_text() or ""
    print(i,len(t),"|",t[:100].replace("\n"," "))
cj=json.load(open(r"D:\Projects\judol-imphnen\submit\ASTONBET_claims.json"))
bad=[c for c in cj["claims"] if c["evidence_page"]>len(r.pages)]
print("bad pages",bad)
print("all item counts",len(cj["claims"]))
