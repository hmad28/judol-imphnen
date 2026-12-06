#!/usr/bin/env python3
"""Submit dossier ke imphnen.dev otomatis.

Pakai:  .venv/Scripts/python work/submit_auto.py [BRAND ...]
Login Google manual sekali di window yang terbuka (profil disimpan di work/profile).
Setelah dashboard tim kelihatan, script lanjut sendiri: upload claims.json + dossier.pdf,
baca preview, klik kirim, tunggu jeda 5 menit, lalu lanjut ke brand berikutnya.
"""
import json, os, sys, time
from playwright.sync_api import sync_playwright

W = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(W)
MAN = json.load(open(f"{W}/manifest.json", encoding="utf-8"))
BASE = "https://imphnen.dev/hackaton-anti-judol"
LOGDIR = f"{W}/submit_logs"
os.makedirs(LOGDIR, exist_ok=True)

wanted = [a.upper() for a in sys.argv[1:]]
rows = [r for r in MAN["rendered"] if not wanted or r["brand"] in wanted]
rows.sort(key=lambda r: -r["points"])
print("paket:", [(r["brand"], r["points"]) for r in rows])


def save_log(brand, text, shot):
    with open(f"{LOGDIR}/{brand}.txt", "w", encoding="utf-8") as f:
        f.write(text)
    print(f"[{brand}] hasil disimpan -> {LOGDIR}/{brand}.txt ; screenshot {shot}")


with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        f"{W}/profile", headless=False, viewport={"width": 1366, "height": 900},
        args=["--disable-blink-features=AutomationControlled"])
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.goto(f"{BASE}/submit")
    print("Kalau diminta, login Google dulu. Menunggu dashboard submit siap (maks 15 menit)...")
    deadline = time.time() + 900
    while time.time() < deadline:
        if "/masuk" not in pg.url and pg.query_selector("input[type=file]"):
            break
        pg.wait_for_timeout(3000)
    if "/masuk" in pg.url or not pg.query_selector("input[type=file]"):
        print("BELUM LOGIN / form tidak ketemu. URL:", pg.url)
        print("Semua file yang siap:", [(r["brand"], r["pdf"]) for r in rows])
        ctx.close()
        sys.exit(2)

    results = []
    for i, r in enumerate(rows):
        d = os.path.join(W, "deep", r["brand"])
        cj, pdf = f"{d}/claims.json", r["pdf"]
        pg.goto(f"{BASE}/submit")
        pg.wait_for_selector("input[type=file]", timeout=60000)
        files = pg.query_selector_all("input[type=file]")
        files[0].set_input_files(cj)
        if len(files) > 1:
            files[1].set_input_files(pdf)
        else:
            files[0].set_input_files([cj, pdf])
        pg.wait_for_timeout(2500)
        preview = pg.inner_text("body")
        btn = None
        for b in pg.query_selector_all("button"):
            t = (b.inner_text() or "").lower()
            if "kirim" in t:
                btn = b
                break
        shot = f"{LOGDIR}/{r['brand']}_preview.png"
        pg.screenshot(path=shot, full_page=True)
        if not btn:
            save_log(r["brand"], preview, shot)
            continue
        btn.click()
        pg.wait_for_timeout(6000)
        body = pg.inner_text("body")
        shot2 = f"{LOGDIR}/{r['brand']}_result.png"
        pg.screenshot(path=shot2, full_page=True)
        save_log(r["brand"], body, shot2)
        results.append({"brand": r["brand"], "seed": r["seed"], "body_head": body[:400]})
        if i < len(rows) - 1:
            # server menegakkan jeda 5 menit; tunggu 5m10s
            time.sleep(310)
    json.dump(results, open(f"{W}/submit_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ctx.close()
