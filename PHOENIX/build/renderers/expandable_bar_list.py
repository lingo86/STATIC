"""
Renderer for the expandable-bar-list component.

JSON schema:
{
  "heading": { "numeral?": "III", "label": "...", "title": "...", "desc?": "..." },
  "items": [
    {
      "name": "Cloud & Containers",
      "percentage": 67.5,
      "description": "Two-thirds of backend postings...",
      "tags": ["AWS", "Docker", "Kubernetes"]
    }
  ]
}
"""

COMPONENT_NAME = "expandable-bar-list"

import re
from html import escape, unescape

from . import _heading


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    items = []
    # Split on expand-bar boundaries (each item starts with <div class="expand-bar )
    bar_chunks = re.split(r'<div class="expand-bar\s+reveal">', html)[1:]

    for chunk in bar_chunks:
        item = {}

        m = re.search(r'class="expand-bar__label"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            item["name"] = unescape(m.group(1).strip())

        m = re.search(r'class="expand-bar__value"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            pct_text = m.group(1).strip().replace("%", "")
            item["percentage"] = float(pct_text)

        m = re.search(r'class="expand-bar__desc"[^>]*>\s*(.*?)\s*</p>', chunk, re.DOTALL)
        if m:
            item["description"] = unescape(m.group(1).strip())

        tags = re.findall(r'class="tag[^"]*"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        item["tags"] = [unescape(t.strip()) for t in tags]

        items.append(item)

    data["items"] = items
    return data


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def _fmt_pct(val):
    return f"{val:g}"


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="expand-bars">')
    parts.append('  <div class="expand-bars__list">')

    for item in data["items"]:
        pct = _fmt_pct(item["percentage"])
        parts.append("")
        parts.append('    <div class="expand-bar reveal">')
        parts.append('      <div class="expand-bar__header">')
        parts.append(
            f'        <span class="expand-bar__label">{escape(item["name"])}</span>'
        )
        parts.append(
            f'        <div class="expand-bar__track">'
            f'<div class="expand-bar__fill" style="width:{pct}%"></div>'
            f"</div>"
        )
        parts.append(
            f'        <span class="expand-bar__value">{pct}%</span>'
        )
        parts.append('        <span class="expand-bar__chevron">&#9662;</span>')
        parts.append("      </div>")
        parts.append('      <div class="expand-bar__body">')
        parts.append(
            f'        <p class="expand-bar__desc">{escape(item["description"])}</p>'
        )
        if item.get("tags"):
            parts.append('        <div class="expand-bar__tags">')
            for tag in item["tags"]:
                parts.append(
                    f'          <span class="tag tag--outline">{escape(tag)}</span>'
                )
            parts.append("        </div>")
        parts.append("      </div>")
        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
