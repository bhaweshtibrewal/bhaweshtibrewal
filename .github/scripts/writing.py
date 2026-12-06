"""Writes the five newest pieces from bhaweshtibrewal.com's RSS feed between the WRITING markers in README.md."""
import re, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://bhaweshtibrewal.com/resources/rss.xml"
req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-writing/1.0"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
items = []
for it in root.iter("item"):
    title, link, date = it.findtext("title", "").strip(), it.findtext("link", "").strip(), it.findtext("pubDate", "")
    if title and link:
        items.append((parsedate_to_datetime(date) if date else None, title, link))
items.sort(key=lambda x: x[0].timestamp() if x[0] else 0, reverse=True)
lines = [f"- [{t}]({l}) · {d.strftime('%d %b %Y') if d else ''}".rstrip(" ·") for d, t, l in items[:5]]
lines.append("- [All writing →](https://bhaweshtibrewal.com/resources)")
path = "README.md"
s = open(path, encoding="utf-8").read()
new = re.sub(r"(<!-- WRITING:START -->)(.*?)(<!-- WRITING:END -->)", lambda m: m.group(1) + "\n" + "\n".join(lines) + "\n" + m.group(3), s, flags=re.S)
if new != s:
    open(path, "w", encoding="utf-8").write(new)
    print("updated")
else:
    print("no change")
