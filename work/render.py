
import fitz
p=r"D:\Projects\judol-imphnen\submit\ASTONBET_dossier.pdf"
d=fitz.open(p)
for i in range(len(d)):
    pix=d[i].get_pixmap(dpi=110)
    pix.save(rf"D:\Projects\judol-imphnen\work\shots\pg{i+1}.png")
print("ok",len(d))
