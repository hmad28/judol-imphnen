#!/usr/bin/env python3
"""Infrastructure fingerprint per domain: DNS, TLS cert SAN, favicon hash, IP/ASN."""
import json, socket, ssl, sys, hashlib, base64, concurrent.futures as cf
import requests, urllib3
urllib3.disable_warnings()
try:
    import mmh3
except ImportError:
    mmh3 = None

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
S = requests.Session(); S.headers["user-agent"] = UA
DOH = "https://dns.google/resolve"


def dns(name, rtype):
    try:
        r = S.get(DOH, params={"name": name, "type": rtype}, timeout=8)
        j = r.json()
        return sorted({a["data"].rstrip(".") for a in j.get("Answer", [])
                       if a.get("type") in (1, 2, 5, 16)})
    except Exception:
        return []


def cert(dom):
    out = {}
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with socket.create_connection((dom, 443), timeout=12) as sock:
            with ctx.wrap_socket(sock, server_hostname=dom) as ss:
                der = ss.getpeercert(binary_form=True)
        out["sha256"] = hashlib.sha256(der).hexdigest()
        c = x509.load_der_x509_certificate(der)
        san = []
        try:
            ext = c.extensions.get_extension_for_class(x509.SubjectAlternativeName)
            san = ext.value.get_values_for_type(x509.DNSName)
        except Exception:
            pass
        out["san"] = sorted(san)[:40]
        out["issuer"] = {"organizationName": (c.issuer.get_attributes_for_oid(
            x509.NameOID.ORGANIZATION_NAME) or [None])[0].value
            if c.issuer.get_attributes_for_oid(x509.NameOID.ORGANIZATION_NAME) else None,
            "commonName": (c.issuer.get_attributes_for_oid(
                x509.NameOID.COMMON_NAME) or [None])[0].value
            if c.issuer.get_attributes_for_oid(x509.NameOID.COMMON_NAME) else None}
        out["not_after"] = c.not_valid_after_utc.strftime("%Y-%m-%d")
        out["alt_count"] = len(san)
    except Exception as e:
        out["err"] = str(e)[:60]
    return out


def favicon(dom, icon_url=None):
    urls = [icon_url] if icon_url else []
    urls.append(f"https://{dom}/favicon.ico")
    for u in urls:
        if not u:
            continue
        try:
            r = S.get(u, timeout=12, verify=False)
            if r.status_code == 200 and len(r.content) > 60:
                b = r.content
                d = {"url": u, "sha256": hashlib.sha256(b).hexdigest()[:32], "bytes": len(b)}
                if mmh3:
                    d["mmh3"] = mmh3.hash(base64.encodebytes(b))
                return d
        except Exception:
            pass
    return {}


def one(dom):
    return {"domain": dom, "a": dns(dom, "A"), "ns": dns(dom, "NS"),
            "cert": cert(dom), "favicon": favicon(dom)}


def main():
    doms = sys.argv[1:]
    if not doms:
        col = json.load(open("work/collected.json"))
        doms = [c["domain"] for c in col if c.get("status") == 200]
    print(f"infra for {len(doms)}", file=sys.stderr)
    out = {}
    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for i, r in enumerate(ex.map(one, doms)):
            out[r["domain"]] = r
            if i % 30 == 0:
                print(f"  {i}", file=sys.stderr)
    json.dump(out, open("work/infra.json", "w"), indent=1)
    san_shared = {}
    for d, v in out.items():
        for s in v["cert"].get("san", []):
            san_shared.setdefault(s, set()).add(d)
    multi = {k: len(v) for k, v in san_shared.items() if len(v) > 1}
    fav = {}
    for d, v in out.items():
        if v["favicon"].get("mmh3") is not None:
            fav.setdefault(v["favicon"]["mmh3"], set()).add(d)
    print("domains:", len(out), "| SAN shared across >1 domain:", len(multi),
          "| favicon groups:", sum(1 for v in fav.values() if len(v) > 1))


if __name__ == "__main__":
    main()
