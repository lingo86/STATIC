"""
Renderer for the ranked-card-grid component (11).

JSON schema:
{
  "heading": { ... },
  "cards": [
    {
      "title": "Categoria Alpha",
      "percentage": 78,
      "items": [
        "Lorem instrumentum primum ubique praesens"
      ],
      "absences": {
        "label": "Absentia Notabilis",
        "text": "Amet quartum et consectetur..."
      }
    }
  ]
}

absences is optional per card.
"""

COMPONENT_NAME = "ranked-card-grid"

import re
from html import escape, unescape

from . import _heading


def _fmt_pct(val):
    return f"{val:g}"


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    cards = []
    card_chunks = re.split(r'<div class="ranked-card\s+reveal">', html)[1:]
    for chunk in card_chunks:
        card = {}
        m = re.search(
            r'class="ranked-card__title"[^>]*>(.*?)</h3>', chunk, re.DOTALL
        )
        if m:
            card["title"] = unescape(m.group(1).strip())
        m = re.search(
            r'class="ranked-card__pct"[^>]*>(.*?)</span>', chunk, re.DOTALL
        )
        if m:
            pct_text = m.group(1).strip().replace("%", "")
            card["percentage"] = float(pct_text)

        # Bulleted items (text inside the second <span> of each item)
        items = []
        for im in re.finditer(
            r'<div class="ranked-card__item">\s*<span class="ranked-card__item-bullet"></span>\s*<span>(.*?)</span>',
            chunk,
            re.DOTALL,
        ):
            items.append(unescape(im.group(1).strip()))
        card["items"] = items

        # Optional absences section
        am = re.search(
            r'<div class="ranked-card__absences">(.*?)</div>',
            chunk,
            re.DOTALL,
        )
        if am:
            absences = {}
            lm = re.search(
                r'class="ranked-card__absences-label"[^>]*>(.*?)</p>',
                am.group(1),
                re.DOTALL,
            )
            if lm:
                absences["label"] = unescape(lm.group(1).strip())
            tm = re.search(
                r'class="ranked-card__absences-text"[^>]*>(.*?)</p>',
                am.group(1),
                re.DOTALL,
            )
            if tm:
                absences["text"] = unescape(tm.group(1).strip())
            card["absences"] = absences

        cards.append(card)

    data["cards"] = cards
    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="ranked-grid">')
    parts.append('  <div class="ranked-grid__cards">')

    for card in data["cards"]:
        pct = _fmt_pct(card["percentage"])
        parts.append("")
        parts.append('    <div class="ranked-card reveal">')
        parts.append('      <div class="ranked-card__header">')
        parts.append(
            f'        <h3 class="ranked-card__title">'
            f'{escape(card["title"])}</h3>'
        )
        parts.append(
            f'        <span class="ranked-card__pct">{pct}%</span>'
        )
        parts.append("      </div>")
        parts.append(
            f'      <div class="ranked-card__bar">'
            f'<div class="ranked-card__bar-fill" style="width: {pct}%">'
            f"</div></div>"
        )
        parts.append('      <div class="ranked-card__items">')
        for item_text in card["items"]:
            parts.append('        <div class="ranked-card__item">')
            parts.append(
                '          <span class="ranked-card__item-bullet"></span>'
            )
            parts.append(f"          <span>{escape(item_text)}</span>")
            parts.append("        </div>")
        parts.append("      </div>")

        if card.get("absences"):
            abs_data = card["absences"]
            parts.append('      <div class="ranked-card__absences">')
            parts.append(
                f'        <p class="ranked-card__absences-label">'
                f'{escape(abs_data["label"])}</p>'
            )
            parts.append(
                f'        <p class="ranked-card__absences-text">'
                f'{escape(abs_data["text"])}</p>'
            )
            parts.append("      </div>")

        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
