import re
import sys
from pathlib import Path

SITE = Path("site")
problems = []

# The only external host allowed to load scripts or images: the webring widget.
ALLOWED = ("https://euroring.neocities.org/",)

for page in SITE.rglob("*.html"):
    for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), start=1):
        if re.search(r"<script", line, re.IGNORECASE) and not re.search(r'<script[^>]*\ssrc="', line, re.IGNORECASE):
            problems.append(f"{page}:{number}: inline <script> found")
        # Plain <a href> links are allowed; only resources that load on page view are checked.
        for url in re.findall(r'\ssrc="((?:https?:)?//[^"]*)"', line, re.IGNORECASE):
            if not url.startswith(ALLOWED):
                problems.append(f"{page}:{number}: external script or image URL found: {url}")
        if re.search(r"<link", line, re.IGNORECASE) and re.search(r'href="(https?:)?//', line, re.IGNORECASE):
            problems.append(f"{page}:{number}: external stylesheet or icon URL found")

for sheet in SITE.rglob("*.css"):
    text = sheet.read_text(encoding="utf-8")
    if re.search(r"https?://|@import", text):
        problems.append(f"{sheet}: external URL or @import found")

if problems:
    print("FAILED: external resources or scripts found:")
    for problem in problems:
        print("  " + problem)
    sys.exit(1)

print("OK: no scripts or external resources found")
