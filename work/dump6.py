
from pypdf import PdfReader
t=PdfReader(r"D:\Projects\judol-imphnen\submit\ASTONBET_dossier.pdf").pages[5].extract_text()
print(t)
