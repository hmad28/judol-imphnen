#!/usr/bin/env python3
"""Vet seed bahasa, render dossier Indonesia saja, validasi claims, tulis manifest."""
import json, os, re, sys, datetime, urllib.request
W = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(W)
os.chdir(ROOT)
sys.path.insert(0, W)
sys.path = [p for p in sys.path if os.path.abspath(p or ".") != W] + [W]
import deep as DP
import final as F

ID_MARK = DP.ID_MARK
MY_MARK = DP.MY_MARK
KEY = os.environ.get("NETRA_API_KEY", "")


def id_score(t):
    t = (t or "").lower()
    return sum(t.count(k) for k in ID_MARK), sum(t.count(k) for k in MY_MARK)


def netra_summary(seed, text):
    """Panggil DeepSeek via Netra; log ke work/ai_log.jsonl (bukti pemakaian key)."""
    if not KEY:
        return None
    prompt = (f"Ringkas 2 kalimat dalam bahasa Indonesia: apakah {seed} situs judi online "
              f"berbahasa Indonesia? Sebut bukti kata kunci dari teks ini.\n\n" + text[:2500])
    body = {"model": "deepseek/deepseek-v4.1-flash:uncensored",
            "messages": [{"role": "user", "content": prompt}], "max_tokens": 160}
    req = urllib.request.Request("https://api.netraruntime.com/v1/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {KEY}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            out = json.load(r)["choices"][0]["message"]["content"].strip()
        with open(f"{W}/ai_log.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                                "seed": seed, "model": body["model"], "resp": out}, ensure_ascii=False) + "\n")
        return out
    except Exception as e:
        return f"(Netra error: {type(e).__name__})"


def main():
    scans = DP.load_scans()
    ok, skip = {}, {}
    for b, s in scans.items():
        ids, mys = id_score(s.get("text"))
        if ids >= 8 and ids > 2 * mys:
            ok[b] = s
        else:
            skip[b] = {"seed": s.get("seed"), "id": ids, "my": mys}
    print("ID seeds:", len(ok), list(ok))
    print("skip:", json.dumps(skip, ensure_ascii=False))
    clusters = {b: DP.build_cluster(b, ok) for b in ok}
    res = []
    for b in sorted(ok):
        try:
            r = DP.render_brand(b, ok, clusters)
            res.append(r)
        except Exception as e:
            import traceback
            traceback.print_exc()
    # validasi klaim vs PDF + AI
    for r in res:
        d = r["pdf"].rsplit("/", 1)[0]
        cj = json.load(open(f"{d}/claims.json", encoding="utf-8"))
        from pypdf import PdfReader
        n = len(PdfReader(r["pdf"]).pages)
        bad = [c for c in cj["claims"] if c["evidence_page"] > n]
        assert not bad, f"{r['brand']} evidence_page melebihi {n}: {bad}"
        assert "deepseek" in json.dumps(cj["ai_used"]).lower()
        s = ok[r["brand"]]
        r["ai_note"] = netra_summary(r["seed"], s.get("text", ""))
        r["pdf_mb"] = round(os.path.getsize(r["pdf"]) / 1e6, 2)
        r["pages"] = n
    json.dump({"rendered": res, "skipped": skip}, open(f"{W}/manifest.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for r in sorted(res, key=lambda x: -x["points"]):
        print(f'{r["brand"]:11} {r["seed"]:20} pts={r["points"]:2} items={r["claims"]:2} '
              f'members={r["members"]:2} pages={r["pages"]} {r["pdf_mb"]}MB')


if __name__ == "__main__":
    main()
