#!/usr/bin/env python3
"""Fingerprint live judol-candidate domains: trackers, favicon mmh3, TLS SAN, DNS, redirect chain."""
import json, re, os, sys, ssl, socket, base64, hashlib, html, concurrent.futures as cf
import requests, urllib3, mmh3
urllib3.disable_warnings()

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session()
S.headers.update({"user-agent": UA, "accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                  "accept-language": "id-ID,id;q=0.9,en;q=0.8"})
DOH = "https://dns.google/resolve"

KW = ["slot", "gacor", "rtp", "maxwin", "deposit", "withdraw", "bonus", "togel", "pasaran",
      "judi", "bandar", "scatter", "pragmatic", "pg soft", "habanero", "jackpot", "saldo",
      "link alternatif", "minimal deposit", "provider", "taruhan", "putaran", "casino"]


def dns(name, rtype):
    try:
        r = S.get(DOH, params={"name": name, "type": rtype}, timeout=8)
        j = r.json()
        return sorted({a["data"].rstrip(".") for a in j.get("Answer", [])
                       if a.get("type") in (1, 2, 5, 15, 16)})
    except Exception:
        return []


def cert(host):
    out = {}
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((host, 443), timeout=12) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ss:
                der = ss.getpeercert(binary_form=True)
                c = ss.getpeercert() or {}
        out["sha256"] = hashlib.sha256(der).hexdigest()
        san = [v for k, v in (c.get("subjectAltName") or ()) if k == "DNS"]
        out["san"] = sorted(set(san))[:60]
        iss = dict(x[0] for x in c.get("issuer", [])) if c else {}
        out["issuer"] = iss.get("O") or iss.get("CN") or ""
        out["not_before"] = c.get("notBefore", "")
        out["not_after"] = c.get("notAfter", "")
    except Exception as e:
        out["err"] = str(e)[:80]
    return out


def favicon(url):
    try:
        r = S.get(url, timeout=12, verify=False)
        if r.status_code == 200 and len(r.content) > 60:
            b = r.content
            return {"url": url, "mmh3": mmh3.hash(base64.encodebytes(b)),
                    "sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
    except Exception:
        pass
    return {}


def textof(t):
    t = re.sub(r"<script.*?</script>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    return re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\n\s*\n+", "\n", t))


def one(dom):
    o = {"domain": dom}
    try:
        r = S.get(f"https://{dom}/", timeout=25, verify=False, allow_redirects=True)
    except Exception as e:
        try:
            r = S.get(f"http://{dom}/", timeout=25, verify=False, allow_redirects=True)
        except Exception as e2:
            o["err"] = (str(e) + " / " + str(e2))[:160]
            return o
    raw = r.text[:500000]
    o["status"] = r.status_code
    o["final_url"] = r.url
    o["chain"] = [h.headers.get("location", "") for h in r.history][:8]
    o["chain_urls"] = [h.url for h in r.history][:8]
    o["server"] = r.headers.get("server", "")
    o["cf_ray"] = r.headers.get("cf-ray", "")
    o["len"] = len(raw)
    m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    o["title"] = re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:180] if m else ""
    low = raw.lower()
    o["kw"] = {k: (k in low) for k in KW}
    o["ga"] = sorted(set(re.findall(r"\bG-[A-Z0-9]{8,12}\b", raw)))
    o["gtm"] = sorted(set(re.findall(r"\bGTM-[A-Z0-9]{5,9}\b", raw)))
    o["adsense"] = sorted(set(re.findall(r"ca-pub-\d{10,20}", raw)))
    o["pixel"] = sorted(set(re.findall(r"fbq\(\s*['\"]init['\"]\s*,\s*['\"](\d{10,20})", raw))
                         | set(re.findall(r"facebook\.com/tr\?id=(\d{10,20})", raw)))
    o["hotjar"] = sorted(set(re.findall(r"hjid[\"']?\s*[:=]\s*['\"]?(\d{4,9})", raw)))
    o["clarity"] = sorted(set(re.findall(r"clarity\.ms/tag/([a-z0-9]{8,12})", raw)))
    o["tiktok"] = sorted(set(re.findall(r"ttq\.load\(['\"]([A-Z0-9]{15,25})", raw)))
    o["ym"] = sorted(set(re.findall(r"ym\((\d{6,10})", raw)))
    icons = re.findall(r'<link[^>]+rel=["\'][^"\']*icon[^"\']*["\'][^>]*>', raw, re.I)
    icon = ""
    for tag in icons:
        mm = re.search(r'href=["\']([^"\']+)["\']', tag)
        if mm:
            icon = mm.group(1)
            break
    if icon.startswith("//"):
        icon = "https:" + icon
    elif icon.startswith("/"):
        icon = f"https://{dom}{icon}"
    elif icon and not icon.startswith("http"):
        icon = f"https://{dom}/{icon}"
    o["favicon"] = favicon(icon) if icon else {}
    if not o["favicon"]:
        o["favicon"] = favicon(f"https://{dom}/favicon.ico")
    # external anchor hosts (mirror hints)
    hosts = set()
    for h in re.findall(r'href=["\'](?:https?:)?//([a-z0-9.\-]+)', low):
        if dom.split(".")[-2] not in h and len(h) < 60:
            hosts.add(h)
    o["ext_hosts"] = sorted(hosts)[:25]
    o["dns"] = {"a": dns(dom, "A"), "ns": dns(dom, "NS"), "mx": dns(dom, "MX"), "txt": dns(dom, "TXT")[:4]}
    o["cert"] = cert(dom)
    if not o.get("cert", {}).get("san") and o.get("final_url"):
        oh = re.sub(r"^https?://", "", o["final_url"]).split("/")[0]
        if oh != dom:
            o["cert_final"] = cert(oh)
    o["text"] = textof(raw)[:40000]
    return o


def main():
    sites = json.load(open("work/sites.json"))
    live = [s["domain"] for s in sites if s.get("status", 0) < 400 and s.get("score", 0) >= 4]
    print(f"fingerprinting {len(live)}", file=sys.stderr)
    out = {}
    with cf.ThreadPoolExecutor(max_workers=18) as ex:
        for i, r in enumerate(ex.map(one, live)):
            out[r["domain"]] = r
            if r.get("text"):
                os.makedirs("work/fp", exist_ok=True)
                open(f"work/fp/{r['domain']}.txt", "w", encoding="utf-8").write(r["text"])
                r.pop("text", None)
            if i % 40 == 0:
                print(f"  {i}/{len(live)}", file=sys.stderr)
    json.dump(out, open("work/fp.json", "w"), indent=1, ensure_ascii=False)
    print(f"done {len(out)}; with status<400: {sum(1 for v in out.values() if v.get('status',0)<400)}")


if __name__ == "__main__":
    main()
