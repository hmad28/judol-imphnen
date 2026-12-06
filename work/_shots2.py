
import asyncio,time
from playwright.async_api import async_playwright
from PIL import ImageGrab
ARGS=["--host-resolver-rules=MAP astonbet.com 104.21.81.45, MAP astonbet-halo.com 104.21.81.45","--window-position=0,0","--window-size=1280,900"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=ARGS)
        ctx=await b.new_context(viewport=None,locale="id-ID",timezone_id="Asia/Jakarta")
        pg=await ctx.new_page()
        await pg.goto("https://astonbet.com/desktop/home",wait_until="domcontentloaded",timeout=60000)
        await pg.wait_for_timeout(6000)
        await pg.bring_to_front()
        await pg.wait_for_timeout(1000)
        ImageGrab.grab().save(r"D:\Projects\judol-imphnen\work\shots\ast_desktop_home.png")
        print("saved", pg.url)
        await b.close()
asyncio.run(main())
