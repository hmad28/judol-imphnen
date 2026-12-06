#!/usr/bin/env python3
"""Read-only probe for publicly exposed files (DEEP_* items). No exploitation."""
import json, re, sys, time, threading
import requests, urllib3
from concurrent.futures import ThreadPoolExecutor

urllib3.disable_warnings()
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session()
S.headers.update({"user-agent": UA, "accept-language": "id-ID,id;q=0.9,en;q=0.8"})

PATHS = [
    ("/.env", "DEEP_ENV", r"(?m)^[A-Z][A-Z0-9_]{2,}\s*=\s*\S"),
    ("/.env.bak", "DEEP_ENV", r"(?m)^[A-Z][A-Z0-9_]{2,}\s*=\s*\S"),
    ("/.git/config", "DEEP_GIT", r"\[core\]"),
    ("/.git/HEAD", "DEEP_GIT", r"ref:\s*refs/"),
    ("/storage/logs/laravel.log", "DEEP_LOG", r"\[\d{4}-\d\d-\d\d"),
    ("/telescope", "DEEP_LOG", r"(?i)telescope"),
    ("/horizon", "DEEP_LOG", r"(?i)horizon"),
    ("/_ignition/health-check", "DEEP_LOG", r"(?i)ignition|can_execute"),
    ("/server-status", "DEEP_LOG", r"(?i)server status|apache"),
    ("/backup.sql", "DEEP_SQL", r"(?is)(INSERT INTO|CREATE TABLE)"),
    ("/db.sql", "DEEP_SQL", r"(?is)(INSERT INTO|CREATE TABLE)"),
    ("/database.sql", "DEEP_SQL", r"(?is)(INSERT INTO|CREATE TABLE)"),
    ("/dump.sql", "DEEP_SQL", r"(?is)(INSERT INTO|CREATE TABLE)"),
    ("/backup.zip", "DEEP_SQL", None),
    ("/www.zip", "DEEP_SQL", None),
    ("/composer.json", "DEEP_SOURCEMAP", r'"require"'),
    ("/debug.log", "DEEP_LOG", r"(?i)error|exception"),
]

lock = threading.Lock()
out, done = [], [0]


def probe(dom):
    base = dom if dom.startswith("http") else "https://" + dom
    hits = []
    for path, code, pat in PATHS:
        try:
            r = S.get(base + path, timeout=8, verify=False, allow_redirects=False, stream=True)
            if r.status_code not in (200, 206):
                r.close(); continue
            ctype = r.headers.get("content-type", "")
            body = r.raw.read(20000, decode_content=True) if r.raw else b""
            r.close()
            txt = body.decode("utf-8", "ignore")
            if "<html" in txt[:300].lower() and "laravel" not in txt[:2000].lower():
                continue
            if pat and not re.search(pat, txt):
                continue
            hits.append({"path": path, "code": code, "status": r.status_code,
                         "ctype": ctype, "len": len(body), "head": txt[:500]})
        except Exception:
            pass
    with lock:
        done[0] += 1
        if done[0] % 25 == 0:
            print(f"[{done[0]}/{TOTAL}] {len(out)} hits", flush=True)
    return dom, hits


def main():
    global TOTAL
    targets = []
    if len(sys.argv) > 1:
        targets = [a.strip() for a in sys.argv[1:] if a.strip()]
    else:
        e = json.load(open("work/enriched.json", encoding="utf-8"))
        targets = [d["domain"] for d in e.values() if d.get("status") == 200]
    targets = sorted(set(targets))
    TOTAL = len(targets)
    with ThreadPoolExecutor(max_workers=24) as ex:
        for dom, hits in ex.map(probe, targets):
            if hits:
                out.append({"domain": dom, "hits": hits})
                print("HIT", dom, [h["path"] for h in hits], flush=True)
    json.dump(out, open("work/deep_hits.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done", len(out), "domains with hits")


if __name__ == "__main__":
    main()
