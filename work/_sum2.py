import json, sys
b = sys.argv[1]
s = json.load(open(f"work/deep/{b}/scan.json", encoding="utf-8"))
print("brand", b, "seed", s["seed"], "status", s["status"], "final", s["final_url"])
print("title:", (s.get("text") or "")[:0])
print("kw:", {k: v for k, v in s["kw"].items() if v})
print("trackers:", {k: v for k, v in s["trackers"].items() if v})
print("contacts:", [r.get("contacts") for r in s["hosts"].values()][:3])
print("rdap:", {k: s["rdap"].get(k) for k in ("registrar", "created")} if s.get("rdap") else None)
for h, rec in s["hosts"].items():
    r = rec.get("render") or {}
    print(f"[{h}] {rec.get('role')} req_title={(rec.get('title') or '')[:50]!r} render_status={r.get('status')} render_title={(r.get('title') or '')[:50]!r} text_len={len(rec.get('text') or '')} render_text_len={len(r.get('text') or '')}")
    print("   render_text_head:", (r.get("text") or "")[:260].replace("\n", " / "))
print("chains:", s["chains"])
print("alt:", s["alt_doms"], "pay:", s["pay_kinds"])
