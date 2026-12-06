
from pypdf import PdfReader
r=PdfReader(r"D:\Projects\judol-imphnen\submit\ASTONBET_dossier.pdf")
for n in [8,9]:
    t=r.pages[n-1].extract_text()
    print("==== PAGE",n); print(t)
