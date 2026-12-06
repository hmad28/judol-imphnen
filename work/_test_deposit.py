import sys, os
here = os.path.dirname(os.path.abspath(__file__))
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != here]
import re, asyncio
sys.path.insert(0, here)
import final as F

UA = F.UA
STAMP = F.STAMP

async def main():
    async with F.async_playwright() as p:
        br = await p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled", "--no-sandbox"])
        ctx = await br.new_context(user_agent=UA, viewport={"width": 1440, "height": 900},
                                   locale="id-ID", timezone_id="Asia/Jakarta", ignore_https_errors=True)
        for url in ["https://b2slt898.rest/account/deposit", "https://b2slt898.rest/info/faq-deposit"]:
            pg = await ctx.new_page()
            try:
                r = await pg.goto(url, wait_until="domcontentloaded", timeout=45000)
                await pg.wait_for_timeout(6000)
                for _ in range(4):
                    t = (await pg.title() or "").lower()
                    if "just a moment" in t:
                        await pg.wait_for_timeout(4000)
                    else:
                        break
                txt = await pg.evaluate("document.body ? document.body.innerText : ''")
                print("=" * 70)
                print(url, "status", r.status if r else None, "title", await pg.title())
                print("final_url", pg.url)
                print("TEXT:", re.sub(r"\n{2,}", "\n", txt)[:1500])
                html = await pg.content()
                for pat in [r"\b(BCA|BNI|BRI|MANDIRI|CIMB|PERMATA|DANAMON|BSI|BTN|OVO|DANA|GOPAY|SHOPEEPAY|LINKAJA|QRIS)\b",
                            r"NMID\s*[:\-]?\s*[A-Z0-9]{8,}", r"\b\d{8,16}\b"]:
                    m = re.findall(pat, html, re.I)
                    print("  ", pat[:20], "->", sorted(set(m))[:12])
            except Exception as e:
                print(url, "ERR", str(e)[:120])
            finally:
                await pg.close()
        await br.close()

asyncio.run(main())
