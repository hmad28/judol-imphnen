import sys, re, json
dom = sys.argv[1]
pat = sys.argv[2] if len(sys.argv) > 2 else r"(BCA|MANDIRI|BNI|BRI|DANA|OVO|GOPAY|QRIS|NMID|rekening|a/n|Atas Nama|RTP|pasaran|deposit)"
txt = open(f"work/pages/{dom}.txt", encoding="utf-8", errors="ignore").read()
print("LEN", len(txt))
seen = set()
for m in re.finditer(pat, txt, re.I):
    a = max(0, m.start() - 70); b = min(len(txt), m.end() + 90)
    snip = re.sub(r"\s+", " ", txt[a:b]).strip()
    key = snip[:50]
    if key in seen:
        continue
    seen.add(key)
    print("...", snip)
    if len(seen) > 24:
        break
