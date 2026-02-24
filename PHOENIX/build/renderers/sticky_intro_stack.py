"""
Renderer for the sticky-intro-stack component.

Tagline and note may contain inline HTML (<strong>, etc.) — preserved as-is.
Card tag styles (signal-fill, outline, etc.) and overline styles are stored
in the data so the user can control color assignments.

JSON schema:
{
  "heading": { "numeral?": "II", "label": "...", "title": "...", "desc?": "..." },
  "tagline": "<strong>Five specializations</strong> emerge from...",
  "note": "Note: The takeaway...",          // optional
  "cards": [
    {
      "overline": "51.7% Market Share",
      "overline_style": "signal",
      "heading": "React Developer",
      "description": "The default. Majority share...",
      "tags": [
        { "label": "React", "style": "signal-fill" },
        { "label": "Redux/Zustand", "style": "outline" }
      ]
    }
  ]
}
"""

COMPONENT_NAME = "sticky-intro-stack"

import re
from html import escape, unescape

from . import _heading


# ---------------------------------------------------------------------------
# Extract
# ---------------------------------------------------------------------------

def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    # Tagline (may contain inline HTML)
    m = re.search(
        r'class="sticky-intro__tagline"[^>]*>\s*(.*?)\s*</p>', html, re.DOTALL
    )
    if m:
        data["tagline"] = m.group(1).strip()

    # Note (optional, may contain inline HTML)
    m = re.search(
        r'class="sticky-intro__note"[^>]*>\s*(.*?)\s*</p>', html, re.DOTALL
    )
    if m:
        data["note"] = m.group(1).strip()

    # Cards
    cards = []
    card_chunks = re.split(r'<article class="anatomy-card', html)[1:]

    for chunk in card_chunks:
        card = {}

        # Overline with style modifier
        m = re.search(
            r'class="anatomy-card__overline\s+anatomy-card__overline--([\w-]+)"'
            r'[^>]*>(.*?)</span>',
            chunk, re.DOTALL,
        )
        if m:
            card["overline_style"] = m.group(1)
            card["overline"] = unescape(m.group(2).strip())

        m = re.search(
            r'class="anatomy-card__heading"[^>]*>(.*?)</h3>', chunk, re.DOTALL
        )
        if m:
            card["heading"] = unescape(m.group(1).strip())

        m = re.search(
            r'class="anatomy-card__desc"[^>]*>\s*(.*?)\s*</p>', chunk, re.DOTALL
        )
        if m:
            card["description"] = m.group(1).strip()

        # Tags with style modifiers
        tags = []
        for tm in re.finditer(
            r'class="tag\s+tag--([\w-]+)"[^>]*>(.*?)</span>', chunk, re.DOTALL
        ):
            tags.append({
                "label": unescape(tm.group(2).strip()),
                "style": tm.group(1),
            })
        card["tags"] = tags

        cards.append(card)

    data["cards"] = cards
    return data


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------

def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="sticky-intro">')
    parts.append('  <div class="sticky-intro__grid">')
    parts.append("")
    parts.append('    <div class="sticky-intro__left reveal">')
    # Tagline (raw HTML content)
    parts.append(f'      <p class="sticky-intro__tagline">')
    parts.append(f"        {data['tagline']}")
    parts.append(f"      </p>")
    if data.get("note"):
        parts.append(f'      <p class="sticky-intro__note">')
        parts.append(f"        {data['note']}")
        parts.append(f"      </p>")
    parts.append("    </div>")
    parts.append("")
    parts.append('    <div class="sticky-intro__cards">')

    for card in data["cards"]:
        parts.append("")
        parts.append('      <article class="anatomy-card reveal" role="listitem">')

        style = card.get("overline_style", "signal")
        parts.append(
            f'        <span class="anatomy-card__overline '
            f'anatomy-card__overline--{style}">'
            f'{escape(card["overline"])}</span>'
        )
        parts.append(
            f'        <h3 class="anatomy-card__heading">'
            f'{escape(card["heading"])}</h3>'
        )
        # Description (may contain inline HTML from original content)
        parts.append(f'        <p class="anatomy-card__desc">')
        parts.append(f"          {card['description']}")
        parts.append(f"        </p>")

        if card.get("tags"):
            parts.append('        <div class="anatomy-card__tags">')
            for tag in card["tags"]:
                style = tag.get("style", "outline")
                parts.append(
                    f'          <span class="tag tag--{style}">'
                    f'{escape(tag["label"])}</span>'
                )
            parts.append("        </div>")

        parts.append("      </article>")

    parts.append("")
    parts.append("    </div>")
    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    return "\n".join(parts)
