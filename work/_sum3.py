import json, sys
for b in sys.argv[1:]:
    d = json.load(open(f"work/deep/{b}/evidence.json", encoding="utf-8"))
    s = json.load(open(f"work/deep/{b}/scan.json", encoding="utf-8"))
    print("=" * 60)
    print(b, "seed", d["seed"], "points", d["raw_points"], "members", len(d["members"]))
    print("instruments:", s.get("instruments"))
    print("claims:", [(c["item_code"], c["evidence_page"]) for c in d["claims"]])
    for m in d["members"]:
        print("  ", m["domain"], "|", m["classes"])
