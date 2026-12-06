import json, sys
inf = json.load(open("work/infra.json"))
for d in sys.argv[1:]:
    v = inf.get(d, {})
    c = v.get("cert", {})
    print(f"== {d}: A={v.get('a')} NS={v.get('ns')}")
    print(f"   cert issuer={c.get('issuer',{}).get('organizationName')} not_after={c.get('not_after')} err={c.get('err')}")
    print(f"   SAN({len(c.get('san',[]))}): {c.get('san',[])[:25]}")
    print(f"   favicon={v.get('favicon',{}).get('mmh3')}")
