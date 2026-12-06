#!/usr/bin/env python3
"""Run the full pipeline for every brand in the plan."""
import json, os, sys, subprocess, time, traceback

PY = sys.executable
plan = json.load(open("work/plan.json"))
only = sys.argv[1:] or [b for b, p in plan.items() if p.get("seed")]
log = {}
if os.path.exists("work/runlog.json"):
    log = json.load(open("work/runlog.json"))

for b in only:
    if b in log and log[b].get("ok"):
        print(f"skip {b}", flush=True)
        continue
    t0 = time.time()
    try:
        r = subprocess.run([PY, "work/make.py", b], capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            raise RuntimeError((r.stderr or r.stdout)[-500:])
        r2 = subprocess.run([PY, "work/render.py", b], capture_output=True, text=True, timeout=600)
        if r2.returncode != 0:
            raise RuntimeError((r2.stderr or r2.stdout)[-800:])
        line = r2.stdout.strip().splitlines()[-1]
        rec = eval(line) if line.startswith("(") else line
        if isinstance(rec, tuple):
            _, seed, ncl, pts, nmem, pdf = rec
            log[b] = {"ok": True, "seed": seed, "claims": ncl, "points": pts, "members": nmem,
                      "pdf": pdf, "size": os.path.getsize(pdf), "secs": round(time.time() - t0)}
        else:
            log[b] = {"ok": True, "raw": line, "secs": round(time.time() - t0)}
        print(f"OK  {b:11s} {log[b]}", flush=True)
    except Exception as e:
        log[b] = {"ok": False, "err": str(e)[-300:], "secs": round(time.time() - t0)}
        print(f"ERR {b:11s} {log[b]['err'][:200]}", flush=True)
    json.dump(log, open("work/runlog.json", "w"), indent=1, ensure_ascii=False)

ok = [b for b, v in log.items() if v.get("ok")]
print(f"\n=== {len(ok)} ok / {len(log)} attempted ===")
tot = sum(v.get("points", 0) for v in log.values() if v.get("ok"))
capped = sum(min(20, v.get("points", 0)) for v in log.values() if v.get("ok"))
print(f"raw points {tot} | capped per cluster {capped}")
for b, v in sorted(log.items(), key=lambda x: -x[1].get("points", 0)):
    if v.get("ok"):
        print(f"  {b:11s} {v['seed']:22s} claims={v['claims']:2d} pts={v['points']:2d} mem={v['members']:2d} {v['size']//1024}KB")
