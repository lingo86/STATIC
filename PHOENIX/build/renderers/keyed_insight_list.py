"""
Renderer for the keyed-insight-list component.

Each insight has a key phrase (bold topic), body text (may contain inline
HTML like <strong> and <em>), and an accent color that cycles through
the palette: signal, moss, rust, gold, sage.

JSON schema:
{
  "heading": { "numeral?": "IV", "label": "Observations", "title": "..." },
  "insights": [
    { "key": "JavaScript and TypeScript", "text": "Are the undisputed..." },
    ...
  ]
}
"""

COMPONENT_NAME = "keyed-insight-list"

import re
from html import unescape

from . import _heading


ACCENT_CYCLE = ["signal", "moss", "rust", "gold", "sage"]


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    insights = []

    for item in re.finditer(
        r'<div class="insight-list__item[^"]*">(.*?)</div>\s*</div>\s*</div>',
        html, re.DOTALL,
    ):
        block = item.group(1)

        key_m = re.search(
            r'class="insight-list__key"[^>]*>(.*?)</h3>', block, re.DOTALL
        )
        text_m = re.search(
            r'class="insight-list__text"[^>]*>\s*(.*?)\s*</p>', block, re.DOTALL
        )

        if key_m and text_m:
            insights.append({
                "key": unescape(key_m.group(1).strip()),
                "text": text_m.group(1).strip(),  # preserve inline HTML
            })

    data["insights"] = insights
    return data


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="insight-list">')
    parts.append('  <div class="insight-list__items">')

    for i, insight in enumerate(data["insights"]):
        accent = ACCENT_CYCLE[i % len(ACCENT_CYCLE)]
        parts.append("")
        parts.append('    <div class="insight-list__item reveal">')
        parts.append(
            f'      <div class="insight-list__accent '
            f'insight-list__accent--{accent}"></div>'
        )
        parts.append('      <div class="insight-list__body">')
        parts.append(
            f'        <h3 class="insight-list__key">{insight["key"]}</h3>'
        )
        parts.append('        <p class="insight-list__text">')
        parts.append(f'          {insight["text"]}')
        parts.append("        </p>")
        parts.append("      </div>")
        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
