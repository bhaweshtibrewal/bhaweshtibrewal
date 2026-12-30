"""Writes departments.txt ("<count> <department>" per line) from the hub catalogue: the public AI crew, live."""
import collections, json, re, sys, urllib.request
URL = "https://raw.githubusercontent.com/" + "bhaweshtibrewal" + "/xtarvrse-skills/main/catalog/skills.json"
data = json.loads(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "profile-refresh/1.0"}), timeout=30).read())
skills = data["skills"] if isinstance(data, dict) else data
# Every AI agent counts, Frontier Mode (the operating mode, area operations) too: 115 (his words 30 Dec 12:18 and 13:17).
c = collections.Counter(s["area"] for s in skills if s.get("area"))
bad = [a for a in c if not re.fullmatch(r"[a-z]+(?:-[a-z]+)*", a) or len(a) > 30]
if bad or len(c) > 20:
    sys.exit(f"refusing unexpected department names: {bad[:3]}")  # README alt text is built from these
assert sum(c.values()) > 0
label = lambda a: a.replace("-", " ").capitalize()
open(sys.argv[1], "w").write("".join(f"{n:4d} {label(a)}\n" for a, n in c.most_common()))
print("crew", sum(c.values()), "in", len(c), "departments")
