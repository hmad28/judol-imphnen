import json, sys
col = json.load(open("work/collected.json"))
print("records", len(col))
wp = [c for c in col if c.get("pay_score", 0) >= 3]
print("with payment evidence", len(wp))
for c in sorted(wp, key=lambda x: -x["pay_score"])[:30]:
    bp = c.get("bank_pay", {})
    print(f'{c["pay_score"]:2d} {c["domain"]:24s} hold={str(bp.get("holders"))[:42]:42s} acct={str(bp.get("acct_like"))[:34]:34s} {c.get("pay_url","")[:44]}')
