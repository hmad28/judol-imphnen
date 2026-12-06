import requests, re, urllib3
urllib3.disable_warnings()
S = requests.Session()
S.headers.update({"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36",
                  "accept-language": "id-ID,id;q=0.9"})
cands = ["aladincash.org", "aladincash99.net", "aladinncash.online", "aladincash.cc", "aladincash.store",
         "aon888.com", "aon888id.org", "aon888s.net", "aon888.info", "aon888.net", "aon888.org",
         "aon888.id", "aon888.xyz", "aon888.bet", "aon888.club"]
for d in cands:
    try:
        r = S.get(f"https://{d}/", timeout=20, verify=False, allow_redirects=True)
        t = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", r.text, flags=re.S | re.I))
        t = re.sub(r"\s+", " ", t)
        title = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.S | re.I)
        print(f"{d:20s} {r.status_code} len={len(r.text):7d} final={r.url[:45]:45s} title={(title.group(1).strip()[:60] if title else '')!r}")
        print("    ", t[:200])
    except Exception as e:
        print(f"{d:20s} ERR {str(e)[:70]}")
