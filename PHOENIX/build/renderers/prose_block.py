"""
Renderer for the prose-block component.

Body content may contain inline HTML (<strong>, <em>, etc.) which is
preserved as-is in the JSON and rendered without escaping.

JSON schema:
{
  "heading": { "numeral?": "I", "label": "Overview", "title": "..." },
  "body": [
    { "type": "p",         "content": "Plain or <strong>rich</strong> text..." },
    { "type": "pullquote", "content": "A highlighted quote..." }
  ]
}
"""

COMPONENT_NAME = "prose-block"

import re
from html import unescape

from . import _heading


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    body = []

    # Isolate prose-block__body content
    m = re.search(
        r'<div class="prose-block__body">(.*?)</div>\s*</div>',
        html, re.DOTALL,
    )
    if not m:
        data["body"] = body
        return data

    body_html = m.group(1)

    # Walk through top-level elements in order
    # We match <blockquote> and <p> tags. Blockquotes come first when present
    # at a given position; inner <p> inside blockquote is consumed by the
    # blockquote match.
    for elem in re.finditer(
        r"<(blockquote|p)\b[^>]*>(.*?)</\1>", body_html, re.DOTALL
    ):
        tag = elem.group(1)
        inner = elem.group(2).strip()

        if tag == "blockquote":
            # Extract the pullquote-text paragraph inside the blockquote
            pm = re.search(
                r'class="prose-block__pullquote-text"[^>]*>\s*(.*?)\s*</p>',
                inner, re.DOTALL,
            )
            if pm:
                body.append({"type": "pullquote", "content": pm.group(1).strip()})
        else:
            # Skip the pullquote-text <p> if the outer regex somehow matched it
            if "prose-block__pullquote-text" in elem.group(0):
                continue
            body.append({"type": "p", "content": inner})

    data["body"] = body
    return data


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="prose-block reveal">')
    parts.append('  <div class="prose-block__body">')

    for block in data["body"]:
        if block["type"] == "pullquote":
            parts.append("")
            parts.append('    <blockquote class="prose-block__pullquote">')
            parts.append('      <p class="prose-block__pullquote-text">')
            parts.append(f"        {block['content']}")
            parts.append("      </p>")
            parts.append("    </blockquote>")
        else:
            parts.append("    <p>")
            parts.append(f"      {block['content']}")
            parts.append("    </p>")

    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
