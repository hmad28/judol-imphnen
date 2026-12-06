import json
fp = json.load(open("work/fp.json", encoding="utf-8"))
inf = json.load(open("work/infra.json", encoding="utf-8"))
for b in ["AONCASH", "BANDAR55", "LIGA855", "SLOTKING69", "ASTONBET", "AGENT855",
          "ALADINCASH", "AON888", "GOODBOLA", "IDOLA188"]:
    rows = [(d, v.get("status"), (v.get("title") or "")[:30]) for d, v in fp.items() if d.split(".")[0] == b.lower()]
    inr = [d for d in inf if d.split(".")[0] == b.lower()]
    print(f"{b}: fp={len(rows)} infra={len(inr)}")
    for r in rows[:8]:
        print("    fp", r)
    for d in inr[:4]:
        print("    infra", d, inf[d].get("ns"))
