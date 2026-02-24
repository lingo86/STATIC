"""
Renderer for the feature-card-grid component (12).

JSON schema:
{
  "heading": { ... },
  "cards": [
    {
      "stat": "1,247",
      "stat_style": "",
      "featured": true,
      "label": "Positiones Totales",
      "description": "Praesent lacinia..."
    }
  ],
  "footnote": "<strong>Nota methodologica:</strong> Lorem ipsum..."
}

stat_style: "" (default/signal color) or "ink"
featured: true for span-2 accent card
footnote: optional, may contain inline HTML (<strong>)
"""

COMPONENT_NAME = "feature-card-grid"

import re
from html import escape, unescape

from . import _heading


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    cards = []
    card_chunks = re.split(r'<div class="feature-card\b', html)[1:]
    for chunk in card_chunks:
        card = {}
        # Check if featured
        card["featured"] = "feature-card--featured" in chunk.split(">")[0]

        m = re.search(
            r'class="feature-card__stat([^"]*)"[^>]*>(.*?)</p>',
            chunk,
            re.DOTALL,
        )
        if m:
            stat_cls = m.group(1)
            card["stat"] = unescape(m.group(2).strip())
            card["stat_style"] = "ink" if "--ink" in stat_cls else ""

        m = re.search(
            r'class="feature-card__label"[^>]*>(.*?)</p>',
            chunk,
            re.DOTALL,
        )
        if m:
            card["label"] = unescape(m.group(1).strip())

        m = re.search(
            r'class="feature-card__desc"[^>]*>\s*(.*?)\s*</p>',
            chunk,
            re.DOTALL,
        )
        if m:
            card["description"] = unescape(m.group(1).strip())

        cards.append(card)

    data["cards"] = cards

    # Footnote (may contain inline HTML)
    m = re.search(
        r'class="feature-grid__footnote[^"]*"[^>]*>\s*(.*?)\s*</div>',
        html,
        re.DOTALL,
    )
    if m:
        data["footnote"] = m.group(1).strip()

    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="feature-grid">')
    parts.append('  <div class="feature-grid__cards">')

    for card in data["cards"]:
        featured_cls = " feature-card--featured" if card.get("featured") else ""
        stat_cls = " feature-card__stat--ink" if card.get("stat_style") == "ink" else ""

        parts.append("")
        parts.append(
            f'    <div class="feature-card{featured_cls} reveal">'
        )
        parts.append(
            f'      <p class="feature-card__stat{stat_cls}">'
            f'{escape(card["stat"])}</p>'
        )
        parts.append(
            f'      <p class="feature-card__label">'
            f'{escape(card["label"])}</p>'
        )
        parts.append(f'      <p class="feature-card__desc">')
        parts.append(f'        {escape(card["description"])}')
        parts.append("      </p>")
        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")

    # Footnote (preserved as raw HTML)
    if data.get("footnote"):
        parts.append("")
        parts.append('  <div class="feature-grid__footnote reveal">')
        parts.append(f"    {data['footnote']}")
        parts.append("  </div>")

    parts.append("</div>")
    return "\n".join(parts)
