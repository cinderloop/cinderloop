"""Render the latest AshenAsserts posts into README.md between the BLOG-POST-LIST markers."""
import html, re, urllib.request, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED, COUNT, README = "https://ashenasserts.hashnode.dev/rss.xml", 4, "README.md"

req = urllib.request.Request(FEED, headers={"User-Agent": "profile-readme-bot"})
root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
rows = []
for item in root.iter("item"):
    title = html.escape(item.findtext("title", "").strip())
    url = html.escape(item.findtext("link", "").strip())
    desc = html.escape(item.findtext("description", "").strip())
    date = parsedate_to_datetime(item.findtext("pubDate")).strftime("%b %-d, %Y")
    enc = item.find("enclosure")
    cover = html.escape(enc.get("url")) if enc is not None else ""
    img = f'<a href="{url}"><img src="{cover}" alt="{title}" width="100%"></a>' if cover else ""
    rows.append((parsedate_to_datetime(item.findtext("pubDate")),
                 f'<tr><td width="34%">{img}</td><td valign="top"><a href="{url}"><b>{title}</b></a><br>'
                 f'<sub>{date}</sub><br><br>{desc}</td></tr>'))
rows = [r for _, r in sorted(rows, key=lambda x: x[0], reverse=True)[:COUNT]]

text = open(README, encoding="utf-8").read()
new = re.sub(r"(<!-- BLOG-POST-LIST:START -->).*?(<!-- BLOG-POST-LIST:END -->)",
             lambda m: m.group(1) + "\n" + "\n".join(rows) + "\n" + m.group(2), text, flags=re.S)
open(README, "w", encoding="utf-8").write(new)
print(f"rendered {len(rows)} posts")
