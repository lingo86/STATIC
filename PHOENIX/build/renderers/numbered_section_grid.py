"""
Renderer for the numbered-section-grid component (10).

JSON schema:
{
  "heading": { ... },
  "cards": [
    {
      "numeral": "I",
      "label": "Architectura",
      "title": "Structura Principalis",
      "items": [
        { "name": "Lorem Primum Framework", "note": "Fundamentalis" }
      ]
    }
  ]
}
"""

COMPONENT_NAME = "numbered-section-grid"

import re
from html import escape, unescape

from . import _heading


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    cards = []
    card_chunks = re.split(r'<div class="numsec-card\s+reveal">', html)[1:]
    for chunk in card_chunks:
        card = {}
        m = re.search(
            r'class="numsec-card__numeral"[^>]*>(.*?)</p>', chunk, re.DOTALL
        )
        if m:
            card["numeral"] = unescape(m.group(1).strip())
        m = re.search(
            r'class="numsec-card__label"[^>]*>(.*?)</p>', chunk, re.DOTALL
        )
        if m:
            card["label"] = unescape(m.group(1).strip())
        m = re.search(
            r'class="numsec-card__title"[^>]*>(.*?)</h3>', chunk, re.DOTALL
        )
        if m:
            card["title"] = unescape(m.group(1).strip())

        items = []
        for im in re.finditer(
            r'<div class="numsec-card__item">(.*?)</div>',
            chunk,
            re.DOTALL,
        ):
            item = {}
            nm = re.search(
                r'class="numsec-card__item-name"[^>]*>(.*?)</span>',
                im.group(1),
                re.DOTALL,
            )
            if nm:
                item["name"] = unescape(nm.group(1).strip())
            ntm = re.search(
                r'class="numsec-card__item-note"[^>]*>(.*?)</span>',
                im.group(1),
                re.DOTALL,
            )
            if ntm:
                item["note"] = unescape(ntm.group(1).strip())
            items.append(item)
        card["items"] = items
        cards.append(card)

    data["cards"] = cards
    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="numsec-grid">')
    parts.append('  <div class="numsec-grid__cards">')

    for card in data["cards"]:
        parts.append("")
        parts.append('    <div class="numsec-card reveal">')
        parts.append(
            f'      <p class="numsec-card__numeral">'
            f'{escape(card["numeral"])}</p>'
        )
        parts.append(
            f'      <p class="numsec-card__label">'
            f'{escape(card["label"])}</p>'
        )
        parts.append(
            f'      <h3 class="numsec-card__title">'
            f'{escape(card["title"])}</h3>'
        )
        parts.append('      <div class="numsec-card__items">')
        for item in card["items"]:
            parts.append('        <div class="numsec-card__item">')
            parts.append(
                f'          <span class="numsec-card__item-name">'
                f'{escape(item["name"])}</span>'
            )
            parts.append(
                f'          <span class="numsec-card__item-note">'
                f'{escape(item["note"])}</span>'
            )
            parts.append("        </div>")
        parts.append("      </div>")
        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
