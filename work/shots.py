#!/usr/bin/env python3
"""Screenshots for a submission: home, deposit page (if any), link-alternatif (if any)."""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
STAMP = """
window.__stamp = () => {
  const d = new Date();
  const el = document.createElement('div');
  el.textContent = 'Hackathon 303  |  ' + location.href + '  |  ' +
    d.toLocaleString('id-ID',{timeZone:'Asia/Jakarta'}) + ' WIB  |  ' + d.toISOString();
  el.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;background:#0b0c0e;'+
    'color:#fff;font:12px/22px monospace;padding:0 10px;height:22px;overflow:hidden';
  document.body.appendChild(el);
};
"""

async def shoot(ctx, url, path, full=False):
    pg = await ctx.new_page()
    try:
        r = await pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        await pg.wait_for_timeout(4500)
        await pg.evaluate(STAMP)
        await pg.evaluate("window.__stamp()")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=path, full_page=full)
        txt = ""
        try:
            txt = await pg.evaluate("document.body.innerText")
        except Exception:
            pass
        return {"url": url, "status": r.status if r else None, "path": path, "text": txt[:20000]}
    except Exception as e:
        return {"url": url, "error": str(e)[:150]}
    finally:
        await pg.close()

async def main(job_file):
    jobs = json.load(open(job_file))
    os.makedirs("work/shots", exist_ok=True)
    res = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
        ctx = await br.new_context(user_agent=UA, viewport={"width": 1440, "height": 900},
                                   locale="id-ID", timezone_id="Asia/Jakarta",
                                   ignore_https_errors=True, device_scale_factor=1)
        for slug, j in jobs.items():
            out = {}
            out["home"] = await shoot(ctx, j["home"], f"work/shots/{slug}_home.png")
            if j.get("pay"):
                out["pay"] = await shoot(ctx, j["pay"], f"work/shots/{slug}_pay.png")
            if j.get("alt"):
                out["alt"] = await shoot(ctx, j["alt"], f"work/shots/{slug}_alt.png")
            res[slug] = out
            print(f"{slug}: " + " ".join(f"{k}={v.get('status')}" for k, v in out.items()),
                  file=sys.stderr)
        await br.close()
    json.dump(res, open("work/shots.json", "w"), indent=1, ensure_ascii=False)
    print("done", len(res))

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
