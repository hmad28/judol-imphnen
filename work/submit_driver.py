#!/usr/bin/env python3
"""Driver submit imphnen.dev pakai profil Playwright yang sudah login.

  python work/submit_driver.py inspect
  python work/submit_driver.py one BETBERRY
  python work/submit_driver.py all
"""
import json, os, re, sys, time
from playwright.sync_api import sync_playwright

W = r"D:/Projects/judol-imphnen/work"
BASE = "https://imphnen.dev/hackaton-anti-judol"
LOGS = f"{W}/submit_logs"
os.makedirs(LOGS, exist_ok=True)
MAN = json.load(open(f"{W}/manifest.json", encoding="utf-8"))
ROWS = sorted(MAN["rendered"], key=lambda r: -r["points"])


def body(pg):
    try:
        return pg.inner_text("body")
    except Exception:
        return ""


def upload(pg, brand):
    r = next(x for x in ROWS if x["brand"] == brand)
    cj = f"{W}/deep/{brand}/claims.json"
    pdf = r["pdf"]
    pg.goto(f"{BASE}/submit", wait_until="domcontentloaded")
    pg.wait_for_selector("input[type=file]", timeout=60000)
    inputs = pg.query_selector_all("input[type=file]")
    print("file inputs:", len(inputs), [i.get_attribute("accept") for i in inputs])
    if len(inputs) >= 2:
        inputs[0].set_input_files(cj)
        pg.wait_for_timeout(800)
        inputs[1].set_input_files(pdf)
    else:
        inputs[0].set_input_files([cj, pdf])
    pg.wait_for_timeout(3500)
    prev = body(pg)
    open(f"{LOGS}/{brand}_preview.txt", "w", encoding="utf-8").write(prev)
    pg.screenshot(path=f"{LOGS}/{brand}_preview.png", full_page=True)
    return r, prev


def click_send(pg):
    cands = []
    for b in pg.query_selector_all("button"):
        t = (b.inner_text() or "").strip()
        if re.search(r"kirim", t, re.I) and b.is_enabled():
            cands.append((t, b))
    print("tombol kirim:", [c[0] for c in cands])
    if not cands:
        return None
    cands[-1][1].click()
    pg.wait_for_timeout(6000)
    return body(pg)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "inspect"
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(f"{W}/profile", headless=False,
            viewport={"width": 1280, "height": 950},
            args=["--disable-blink-features=AutomationControlled"])
        pg = ctx.pages[0] if ctx.pages else ctx.new_page()
        if mode == "inspect":
            pg.goto(f"{BASE}/submit", wait_until="domcontentloaded")
            pg.wait_for_timeout(3000)
            print("URL", pg.url)
            print(body(pg)[:1200])
            pg.screenshot(path=f"{LOGS}/_inspect.png", full_page=True)
            print("inputs", len(pg.query_selector_all("input")))
            for i, el in enumerate(pg.query_selector_all("input,button,a[role=button]")):
                print(i, el.evaluate("e=>e.tagName"), el.get_attribute("type"),
                      el.get_attribute("name"), (el.inner_text() or "")[:40])
        elif mode == "one":
            brand = sys.argv[2].upper()
            r, prev = upload(pg, brand)
            print(prev[:1500])
            res = click_send(pg)
            if res:
                open(f"{LOGS}/{brand}_result.txt", "w", encoding="utf-8").write(res)
                pg.screenshot(path=f"{LOGS}/{brand}_result.png", full_page=True)
                print("RESULT:", res[:800])
        elif mode == "all":
            done = []
            for i, r in enumerate(ROWS):
                brand = r["brand"]
                try:
                    _r, prev = upload(pg, brand)
                    if "Diabaikan" in prev:
                        print(f"[{brand}] ada kotak Diabaikan, skip klik. Lihat preview.")
                        done.append({"brand": brand, "status": "review"})
                        continue
                    out = click_send(pg)
                    if out:
                        open(f"{LOGS}/{brand}_result.txt", "w", encoding="utf-8").write(out)
                        pg.screenshot(path=f"{LOGS}/{brand}_result.png", full_page=True)
                        ok = "poin" in out.lower() or "submission" in out.lower()
                        done.append({"brand": brand, "status": "sent" if ok else "unknown"})
                        print(f"[{brand}] {out[:300]}")
                    else:
                        done.append({"brand": brand, "status": "no_button"})
                except Exception as e:
                    done.append({"brand": brand, "status": f"err {type(e).__name__}"})
                    print(f"[{brand}] ERR {type(e).__name__} {e}")
                json.dump(done, open(f"{W}/submit_results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                if i < len(ROWS) - 1:
                    print("tunggu jeda 5 menit...", flush=True)
                    time.sleep(315)
        ctx.close()


if __name__ == "__main__":
    main()
