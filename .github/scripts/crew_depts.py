"""Writes departments.txt ("<count> <department>" per line) from the hub catalogue: the public AI crew, live."""
import collections, json, sys, urllib.request
URL = "https://raw.githubusercontent.com/" + "bhaweshtibrewal" + "/xtarvrse-skills/main/catalog/skills.json"
data = json.loads(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "profile-refresh/1.0"}), timeout=30).read())
skills = data["skills"] if isinstance(data, dict) else data
c = collections.Counter(s["area"] for s in skills if s.get("type") != "operating-mode" and s.get("area"))
assert sum(c.values()) > 0
label = lambda a: a.replace("-", " ").capitalize()
open(sys.argv[1], "w").write("".join(f"{n:4d} {label(a)}\n" for a, n in c.most_common()))
print("crew", sum(c.values()), "in", len(c), "departments")
