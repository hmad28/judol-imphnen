import requests, re, sys, urllib3
urllib3.disable_warnings()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
url = sys.argv[1]
s = requests.Session(); s.headers["user-agent"] = UA
r = s.get(url, timeout=25, verify=False)
print("status", r.status_code, "len", len(r.text))
raw = r.text
for kw in ["a/n", "A/N", "atas nama", "Atas Nama", "rekening", "Rekening", "NMID", "QRIS", "virtual"]:
    idxs = [m.start() for m in re.finditer(re.escape(kw), raw)][:3]
    for i in idxs:
        print(f"--[{kw}]-- ... {re.sub(r'\\s+', ' ', raw[max(0,i-90):i+130])}")
print("=== digit runs 8-18 ===")
runs = re.findall(r"\b\d{8,18}\b", raw)
from collections import Counter
for v, c in Counter(runs).most_common(15):
    print(f"  {v} x{c}")
print("=== iframes/scripts src ===")
for m in set(re.findall(r'(?:src|href)="(https?://[^"]{10,90})"', raw))[:12] if False else list(set(re.findall(r'(?:src|href)="(https?://[^"]{10,90})"', raw)))[:25]:
    print("  ", m)
