#!/usr/bin/env python3
"""Playwright recon: render page, capture trackers, favicon, deposit text, screenshot."""
import asyncio, json, os, re, sys, hashlib, time
from urllib.parse import urlparse
from playwright.async_api import async_playwright

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

TRACKER_HOSTS = ("googletagmanager", "google-analytics", "doubleclick", "facebook.net",
                 "facebook.com/tr", "hotjar", "tiktok", "clarity.ms", "yandex",
                 "criteo", "taboola", "smartlook", "sentry.io")

TS = """
window.__stamp = () => {
  const d = new Date();
  const el = document.createElement('div');
  el.id = '__stamp';
  el.textContent = 'Captured ' + location.href + '  |  ' + d.toISOString() +
    '  |  ' + d.toLocaleString('id-ID', {timeZone:'Asia/Jakarta'}) + ' WIB';
  el.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483647;' +
    'background:#111;color:#fff;font:12px/1.6 monospace;padding:6px 10px;text-align:left';
  document.body.appendChild(el);
};
"""

async def grab(ctx, url, name, shots_dir, full=False):
    page = await ctx.new_page()
    reqs = []
    page.on("request", lambda r: reqs.append(r.url))
    out = {"url": url, "reqs": reqs}
    try:
        resp = await page.goto(url, wait_until="domcontentloaded", timeout=45000)
        await page.wait_for_timeout(4500)
        out["status"] = resp.status if resp else None
        out["final_url"] = page.url
        out["title"] = await page.title()
        txt = await page.evaluate("document.body ? document.body.innerText : ''")
        out["text"] = re.sub(r"\n{2,}", "\n", txt)[:12000]
        out["html_len"] = len(await page.content())
        try:
            icon = await page.evaluate("""() => {
              const l = document.querySelector('link[rel*="icon"]');
              return l ? l.href : (location.origin + '/favicon.ico');
            }""")
            out["icon"] = icon
        except Exception:
            out["icon"] = None
        await page.evaluate(TS)
        await page.evaluate("window.__stamp()")
        path = os.path.join(shots_dir, name + ".png")
        await page.screenshot(path=path, full_page=False)
        out["shot"] = path
        await page.close()
    except Exception as e:
        out["error"] = str(e)[:200]
        try:
            await page.close()
        except Exception:
            pass
    # trackers from requests
    ids = {"ga": set(), "gtm": set(), "adsense": set(), "pixel": set(), "other": set()}
    for u in reqs:
        if not any(h in u for h in TRACKER_HOSTS):
            continue
        for m in re.findall(r"\bG-[A-Z0-9]{6,12}\b", u):
            ids["ga"].add(m)
        for m in re.findall(r"\bGTM-[A-Z0-9]{5,9}\b", u):
            ids["gtm"].add(m)
        for m in re.findall(r"ca-pub-\d{10,20}", u):
            ids["adsense"].add(m)
        for m in re.findall(r"[?&]id=(\d{10,20})", u):
            ids["pixel"].add(m)
        for m in re.findall(r"(?:tid|id|pixel_id)=([A-Za-z0-9\-_]{6,24})", u):
            if not re.fullmatch(r"\d{6,}", m):
                ids["other"].add(m)
    out["trackers"] = {k: sorted(v)[:6] for k, v in ids.items()}
    out.pop("reqs", None)
    return out


async def main(domains, shots_dir):
    os.makedirs(shots_dir, exist_ok=True)
    res = {}
    async with async_playwright() as p:
        br = await p.chromium.launch(args=["--disable-blink-features=AutomationControlled"])
        ctx = await br.new_context(user_agent=UA, viewport={"width": 1440, "height": 900},
                                   locale="id-ID", timezone_id="Asia/Jakarta",
                                   ignore_https_errors=True)
        for d in domains:
            r = await grab(ctx, f"https://{d}/", d, shots_dir)
            print(f"[{d}] {r.get('status')} title={r.get('title','')[:60]!r} "
                  f"trackers={r.get('trackers')} err={r.get('error','')}", file=sys.stderr)
            res[d] = r
        await br.close()
    json.dump(res, open("work/recon.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in
                          ("status", "title", "trackers", "icon", "shot", "error")}
                      for k, v in res.items()}, indent=1, ensure_ascii=False)[:4000])


if __name__ == "__main__":
    doms = sys.argv[1:] or ["depo168.live"]
    asyncio.run(main(doms, "work/shots"))
