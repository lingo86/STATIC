"""
Renderer for the numbered-steps component (06).

JSON schema:
{
  "heading": { "numeral?": "III", "label": "...", "title": "...", "desc?": "..." },
  "items": [
    {
      "number": 1,
      "title": "Collectio Datorum",
      "description": "Praesent lacinia...",
      "tags": [ { "label": "Aggregatio", "style": "signal" } ]
    }
  ]
}
"""

COMPONENT_NAME = "numbered-steps"

import re
from html import escape, unescape

from . import _heading


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    items = []
    chunks = re.split(r'<div class="numbered-steps__item\b', html)[1:]
    for chunk in chunks:
        item = {}
        m = re.search(r'class="numbered-steps__circle"[^>]*>(.*?)</div>', chunk, re.DOTALL)
        if m:
            item["number"] = int(m.group(1).strip())
        m = re.search(r'class="numbered-steps__title"[^>]*>(.*?)</h3>', chunk, re.DOTALL)
        if m:
            item["title"] = unescape(m.group(1).strip())
        m = re.search(r'class="numbered-steps__desc"[^>]*>\s*(.*?)\s*</p>', chunk, re.DOTALL)
        if m:
            item["description"] = unescape(m.group(1).strip())
        tags = []
        for tm in re.finditer(r'class="tag\s+tag--([\w-]+)"[^>]*>(.*?)</span>', chunk, re.DOTALL):
            tags.append({"label": unescape(tm.group(2).strip()), "style": tm.group(1)})
        item["tags"] = tags
        items.append(item)

    data["items"] = items
    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="numbered-steps">')
    parts.append('  <div class="numbered-steps__list">')

    for item in data["items"]:
        parts.append("")
        parts.append('    <div class="numbered-steps__item reveal">')
        parts.append(f'      <div class="numbered-steps__circle">{item["number"]}</div>')
        parts.append('      <div class="numbered-steps__content">')
        parts.append(f'        <h3 class="numbered-steps__title">{escape(item["title"])}</h3>')
        parts.append(f'        <p class="numbered-steps__desc">')
        parts.append(f'          {escape(item["description"])}')
        parts.append(f'        </p>')
        if item.get("tags"):
            parts.append('        <div class="numbered-steps__tags">')
            for tag in item["tags"]:
                parts.append(f'          <span class="tag tag--{tag["style"]}">{escape(tag["label"])}</span>')
            parts.append('        </div>')
        parts.append('      </div>')
        parts.append('    </div>')

    parts.append("")
    parts.append('  </div>')
    parts.append('</div>')
    return "\n".join(parts)
