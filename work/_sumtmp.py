import json, os, sys
p = "work/deep/BET2SLOT/scan.json"
s = json.load(open(p, encoding="utf-8"))
print("seed:", s["seed"], "status:", s["status"], "final:", s["final_url"])
print("headers:", s["headers"][:200].replace("\n", " | "))
print("portal_hosts:", s["portal_hosts"])
print("alt_doms:", s["alt_doms"])
print("pay_kinds:", s["pay_kinds"], "instruments:", s["instruments"])
print("deep_claims:", s["deep_claims"])
print("trackers:", {k: v for k, v in s["trackers"].items() if v})
print("kw:", s["kw"])
print("rdap:", {k: s["rdap"].get(k) for k in ("registrar", "created", "expires", "status")})
print("\n--- hosts ---")
for h, rec in s["hosts"].items():
    r = rec.get("render") or {}
    print(f"\n[{h}] role={rec.get('role')} status={rec.get('status')} title={(rec.get('title') or '')[:60]!r}")
    print(f"   text_len={len(rec.get('text') or '')} render_status={r.get('status')} render_text_len={len(r.get('text') or '')} shot={r.get('shot')} err={r.get('error')}")
    print(f"   trackers={rec.get('trackers')} contacts={rec.get('contacts')}")
    if r.get("text"):
        print("   render_title:", (r.get("title") or "")[:70])
        print("   render_text_head:", (r.get("text") or "")[:220].replace("\n", " / "))
    print(f"   favicon={rec.get('favicon')} cert_sha={(rec.get('cert') or {}).get('sha256') if isinstance(rec.get('cert'), dict) else rec.get('cert')}")
    print(f"   dns={rec.get('dns')}")
print("\n--- chains ---")
for c in s["chains"]:
    print("start:", c["start"])
    print("   " + " -> ".join(f"{h['url']}[{h['status']}]" for h in c["hops"]))
    print("   final:", c["final"])

print("\n--- files ---")
for root, _, files in os.walk("work/deep/shots"):
    for f in files:
        fp = os.path.join(root, f)
        print(fp, os.path.getsize(fp))
