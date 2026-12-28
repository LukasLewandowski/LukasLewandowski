"""Renders README.md into one self-contained page, close to how GitHub shows it.

Run: uv run --with markdown-it-py tools/preview.py
"""
import base64
import re
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
MIME = {".svg": "image/svg+xml", ".jpg": "image/jpeg"}


def data_uri(m):
    f = ROOT / m[1]
    return f'src="data:{MIME[f.suffix]};base64,{base64.b64encode(f.read_bytes()).decode()}"'


html = MarkdownIt("commonmark", {"html": True}).enable("table").render((ROOT / "README.md").read_text())
# <picture> follows the system theme; the preview has its own switch, so show one of two images
html = re.sub(r'<picture>\s*<source [^>]*srcset="([^"]+)">\s*<img src="([^"]+)"([^>]*)>\s*</picture>',
              r'<p><img class="day" src="\2"\3><img class="night" src="\1"\3></p>', html)
html = html.replace("<table>\n<thead>\n<tr>\n<th></th>\n<th></th>\n</tr>\n</thead>", '<table class="tools">')
html = re.sub(r'src="(assets/[^"]+)"', data_uri, html)
page = (ROOT / "tools/preview.html").read_text().replace("{{README}}", html)
(ROOT / "preview").mkdir(exist_ok=True)
(ROOT / "preview/index.html").write_text(page)
print(f"preview/index.html {len(page)/1024:.0f} KB")
