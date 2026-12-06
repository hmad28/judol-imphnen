
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True)
        ctx=await b.new_context(viewport={"width":1100,"height":600},locale="id-ID",timezone_id="Asia/Jakarta")
        pg=await ctx.new_page()
        try:
            await pg.goto("https://astonbet.com/",wait_until="domcontentloaded",timeout=45000)
        except Exception as e: print("nav",type(e).__name__)
        await pg.wait_for_timeout(3000)
        print("URL",pg.url)
        print("BODY",(await pg.inner_text("body"))[:300])
        await pg.screenshot(path=r"D:\Projects\judol-imphnen\work\shots\ast_block.png")
        await b.close()
asyncio.run(main())
