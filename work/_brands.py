import re
s = open("work/final.py", encoding="utf-8").read()
m = re.search(r'BRANDS = """(.*?)"""', s, re.S)
b = m.group(1).split()
print(len(b))
print(" ".join(b))
