#!/usr/bin/env python3
"""RDAP (registrar/creation) + IP/ASN enrichment for a list of domains."""
import json, sys, time
import requests

S = requests.Session()
S.headers["user-agent"] = "hackathon303-evidence/1.0 (IMPHNEN)"

def rdap(dom):
    out = {}
    try:
        r = S.get(f"https://rdap.org/domain/{dom}", timeout=20, allow_redirects=True)
        if r.status_code != 200:
            return {"status": r.status_code}
        j = r.json()
        ev = {}
        for e in j.get("events", []):
            ev[e.get("eventAction")] = e.get("eventDate")
        ents = j.get("entities", [])
        reg = ""
        for e in ents:
            if "registrar" in (e.get("roles") or []):
                for v in e.get("vcardArray", [None, []])[1]:
                    if v[0] == "fn":
                        reg = v[3]
        out = {"registrar": reg, "created": ev.get("registration"),
               "updated": ev.get("last changed"), "expires": ev.get("expiration"),
               "status": j.get("status"), "ns": [n.get("ldhName", "").lower()
                                                 for n in j.get("nameservers", [])][:4]}
    except Exception as e:
        out = {"err": str(e)[:60]}
    return out

def ipinfo(ips):
    out = {}
    for i in range(0, len(ips), 90):
        chunk = ips[i:i + 90]
        try:
            r = S.post("http://ip-api.com/batch?fields=query,as,isp,org,country,regionName",
                       json=chunk, timeout=25)
            for row in r.json():
                out[row["query"]] = {"as": row.get("as"), "isp": row.get("isp"),
                                     "org": row.get("org"), "country": row.get("country")}
        except Exception as e:
            out["err"] = str(e)[:60]
        time.sleep(1.2)
    return out

if __name__ == "__main__":
    doms = sys.argv[1:]
    res = {d: rdap(d) for d in doms}
    ips = set()
    inf = json.load(open("work/infra.json"))
    for d in doms:
        ips.update(inf.get(d, {}).get("a", []))
    res["_ip"] = ipinfo(sorted(ips))
    print(json.dumps(res, indent=1)[:3000])
    json.dump(res, open("work/rdap.json", "w"), indent=1)
