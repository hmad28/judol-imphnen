import requests, re, html, sys, urllib3
urllib3.disable_warnings()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
s = requests.Session(); s.headers["user-agent"] = UA
base = sys.argv[1] if len(sys.argv) > 1 else "https://depo168.live/"
paths = sys.argv[2:] or ["deposit.html", "deposit", "rekening.html", "info-rekening.html",
                         "promosi.html", "togel.html"]
for p in paths:
    try:
        r = s.get(base.rstrip("/") + "/" + p.lstrip("/"), timeout=20, verify=False)
        t = re.sub(r"<script.*?</script>", "", r.text, flags=re.S)
        t = re.sub(r"<style.*?</style>", "", t, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t); t = html.unescape(t); t = re.sub(r"\s+", " ", t)
        print(f"{p:22s} {r.status_code} {len(r.text):7d} | {t[:150]}")
    except Exception as e:
        print(f"{p:22s} ERR {str(e)[:70]}")
