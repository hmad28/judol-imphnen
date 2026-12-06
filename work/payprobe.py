import asyncio, sys, re, json
from playwright.async_api import async_playwright
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
async def main(d):
    async with async_playwright() as p:
        b=await p.chromium.launch(); c=await b.new_context(user_agent=UA,viewport={"width":1440,"height":900},locale="id-ID",ignore_https_errors=True)
        pg=await c.new_page(); log=[]
        async def on_resp(r):
            try:
                ct=r.headers.get("content-type","")
                if "json" in ct:
                    body=await r.text()
                    if re.search(r"bank|rekening|qris|ewallet|payment|channel|deposit", body, re.I):
                        log.append((r.url,body[:800]))
            except Exception: pass
        pg.on("response", lambda r: asyncio.create_task(on_resp(r)))
        await pg.goto(f"https://{d}/",wait_until="networkidle",timeout=60000)
        await pg.wait_for_timeout(4000)
        print("JSON responses mentioning payment:", len(log))
        for u,b_ in log[:10]:
            print("\n##",u[:140]); print(b_)
        # try clicking anything with text deposit / top up
        for label in ["DEPOSIT","Deposit","Top Up","TOP UP","Masuk","LOGIN"]:
            try:
                el=pg.get_by_text(label,exact=True).first
                if await el.count():
                    await el.click(timeout=3000); await pg.wait_for_timeout(3000)
                    t=await pg.evaluate("document.body.innerText")
                    print(f"\n-- clicked {label}: text len {len(t)}")
                    m=re.search(r"(?i)(rekening|bank|qris|virtual|deposit)", t)
                    if m:
                        s=max(0,m.start()-100); print(re.sub(r"\s+"," ",t[s:s+900]))
                    break
            except Exception as e:
                pass
        await b.close()
asyncio.run(main(sys.argv[1]))
