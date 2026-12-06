import sys
sys.path.insert(0, "work")
import deep
sc = deep.load_scans()
for b in ["AONCASH", "BANDAR55", "LIGA855", "SLOTKING69"]:
    cl = deep.build_cluster(b, sc)
    print(b, "members", len(cl))
    for m in cl[:6]:
        print("   ", m["domain"], m["classes"])
