import time, sys, json
from playwright.sync_api import sync_playwright
W = r"D:/Projects/judol-imphnen/work"
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(f"{W}/profile", headless=False,
        viewport={"width": 1280, "height": 900}, args=["--disable-blink-features=AutomationControlled"])
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.goto("https://imphnen.dev/hackaton-anti-judol/tim")
    print("WINDOW TERBUKA. Login Google di window ini. URL:", pg.url, flush=True)
    for i in range(240):
        time.sleep(5)
        try:
            u = pg.url
        except Exception:
            break
        if "/masuk" not in u:
            print("LOGIN OK:", u, flush=True)
            print(pg.inner_text("body")[:800], flush=True)
            json.dump({"url": u}, open(f"{W}/login_ok.json", "w"))
            time.sleep(5)
            ctx.close()
            sys.exit(0)
        if i % 12 == 0:
            print("menunggu login...", i * 5, "s", flush=True)
    print("TIMEOUT belum login", flush=True)
    ctx.close()
