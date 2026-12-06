import asyncio, sys, json
from playwright.async_api import async_playwright
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
async def main(d):
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(user_agent=UA,viewport={"width":1440,"height":900},locale="id-ID",ignore_https_errors=True)
        pg=await c.new_page()
        await pg.goto(f"https://{d}/",wait_until="domcontentloaded",timeout=45000)
        await pg.wait_for_timeout(4000)
        links=await pg.evaluate("""()=>[...document.querySelectorAll('a')].map(a=>[a.getAttribute('href')||'',(a.innerText||'').trim().replace(/\s+/g,' ').slice(0,40)]).filter(x=>x[0])""")
        seen=set(); out=[]
        for h,t in links:
            if h in seen: continue
            seen.add(h); out.append((h,t))
        for h,t in out[:60]: print(f"{h[:80]:80s} | {t}")
        await b.close()
asyncio.run(main(sys.argv[1]))
