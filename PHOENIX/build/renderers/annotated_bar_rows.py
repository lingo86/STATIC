"""
Renderer for the annotated-bar-rows component.

JSON schema:
{
  "heading": { "numeral?": "III", "label": "...", "title": "...", "desc?": "..." },
  "items": [
    {
      "name": "Frontend Testing",
      "percentage": 50.6,
      "description": "The most common auxiliary ask...",
      "tags": ["Jest", "Cypress"]
    }
  ]
}
"""

COMPONENT_NAME = "annotated-bar-rows"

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
    # Split on row boundaries
    row_chunks = re.split(r'<div class="anno-bars__row\b', html)[1:]

    for chunk in row_chunks:
        item = {}

        m = re.search(r'class="anno-bars__name"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            item["name"] = unescape(m.group(1).strip())

        m = re.search(r'class="anno-bars__pct"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            pct_text = m.group(1).strip().replace("%", "")
            item["percentage"] = float(pct_text)

        m = re.search(r'class="anno-bars__desc"[^>]*>\s*(.*?)\s*</p>', chunk, re.DOTALL)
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
    parts.append('<div class="anno-bars">')
    parts.append('  <div class="anno-bars__list">')

    for item in data["items"]:
        pct = _fmt_pct(item["percentage"])
        parts.append("")
        parts.append('    <div class="anno-bars__row reveal">')
        parts.append('      <div class="anno-bars__left">')
        parts.append(
            f'        <span class="anno-bars__name">{escape(item["name"])}</span>'
        )
        parts.append(
            f'        <span class="anno-bars__pct">{pct}%</span>'
        )
        parts.append("      </div>")
        parts.append('      <div class="anno-bars__right">')
        parts.append(
            f'        <div class="anno-bars__bar">'
            f'<div class="anno-bars__bar-fill" style="width:{pct}%"></div>'
            f"</div>"
        )
        parts.append(f'        <p class="anno-bars__desc">')
        parts.append(f"          {escape(item['description'])}")
        parts.append(f"        </p>")
        if item.get("tags"):
            parts.append('        <div class="anno-bars__tags">')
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
