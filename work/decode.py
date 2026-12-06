
import cv2
for f in [r"D:\Projects\judol-imphnen\work\shots\ast_home.png",r"D:\Projects\judol-imphnen\work\shots\ast_linkalt.png"]:
    img=cv2.imread(f)
    det=cv2.QRCodeDetector()
    ok,vals,pts,_=det.detectAndDecodeMulti(img)
    print(f,img.shape,ok,vals[:5] if ok else None)
