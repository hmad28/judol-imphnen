
import asyncio,re
from playwright.async_api import async_playwright
ARGS=["--host-resolver-rules=MAP astonbet.com 104.21.81.45, MAP astonbet-halo.com 104.21.81.45"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=ARGS)
        ctx=await b.new_context(viewport={"width":1280,"height":900},locale="id-ID",timezone_id="Asia/Jakarta")
        pg=await ctx.new_page()
        await pg.goto("https://astonbet.com/desktop/home",wait_until="domcontentloaded",timeout=60000)
        await pg.wait_for_timeout(5000)
        print("URL",pg.url)
        await pg.screenshot(path="work/shots/ast_home.png")
        # expand link alternatif via real click
        el=pg.locator(".alternativelink-header").first
        await el.click(force=True,timeout=10000)
        await pg.wait_for_timeout(1500)
        vis=await pg.eval_on_selector(".alternativelink-body","e=>getComputedStyle(e).display")
        print("linkalt display",vis)
        await pg.screenshot(path="work/shots/ast_linkalt.png")
        doms=await pg.eval_on_selector_all(".alternativelink-body a","els=>els.map(e=>[e.innerText,e.href])")
        print("mirrors",doms)
        # scroll to payment/footer
        await pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await pg.wait_for_timeout(1500)
        await pg.screenshot(path="work/shots/ast_footer.png")
        # download page
        await pg.goto("https://astonbet-halo.com/download/apk",wait_until="domcontentloaded",timeout=60000)
        await pg.wait_for_timeout(3000)
        print("DL URL",pg.url)
        await pg.screenshot(path="work/shots/ast_download.png")
        await b.close()
asyncio.run(main())
