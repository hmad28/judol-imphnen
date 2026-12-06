import asyncio, sys, re, json
from playwright.async_api import async_playwright
UA=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

async def main(d):
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(user_agent=UA,viewport={"width":1440,"height":900},locale="id-ID",ignore_https_errors=True)
        pg=await c.new_page()
        reqs=[]
        pg.on("request", lambda r: reqs.append(r.url))
        await pg.goto(f"https://{d}/",wait_until="domcontentloaded",timeout=45000)
        await pg.wait_for_timeout(6000)
        print("TITLE", await pg.title())
        txt=await pg.evaluate("document.body?document.body.innerText:''")
        print("---TEXT---")
        print(re.sub(r"\n{2,}","\n",txt)[:2500])
        print("---ANCHORS---")
        anchors=await pg.evaluate("""()=>[...document.querySelectorAll('a')].map(a=>[(a.getAttribute('href')||''),(a.innerText||'').trim().replace(/\\s+/g,' ').slice(0,30)]).filter(x=>x[0]&&!x[0].startsWith('javascript'))""")
        seen=set()
        for h,t in anchors:
            if h in seen: continue
            seen.add(h)
            print(f"  {h[:80]:80s} | {t}")
        print("---XHR---")
        for u in sorted(set(x for x in reqs if any(k in x for k in ("/api","json","ajax","graphql"))))[:25]:
            print("  ",u[:140])
        await b.close()
asyncio.run(main(sys.argv[1]))
