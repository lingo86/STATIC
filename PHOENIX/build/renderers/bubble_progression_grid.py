"""
Renderer for the bubble-progression-grid component (09).

JSON schema:
{
  "heading": { "numeral?": "V.1", "title": "...", "desc?": "..." },
  "cards": [
    {
      "title": "Lorem Alpha",
      "levels": ["Tiro", "Iun", "Med", "Sen", "Dux"],
      "bubbles": [
        { "active": true, "value": 63 },
        { "active": false }
      ],
      "description": "Incipit dominans..."
    }
  ]
}

Uses subsection-heading (not section-heading).
Bubble sizing JS is included in render output.
"""

COMPONENT_NAME = "bubble-progression-grid"

import re
from html import escape, unescape

from . import _heading


def extract(html):
    data = {}
    data["heading"] = _heading.extract_subheading(html)

    cards = []
    card_chunks = re.split(r'<div class="bubble-grid__card\b', html)[1:]
    for chunk in card_chunks:
        card = {}
        m = re.search(
            r'class="bubble-grid__title"[^>]*>(.*?)</h3>', chunk, re.DOTALL
        )
        if m:
            card["title"] = unescape(m.group(1).strip())

        # Level labels
        levels = []
        for lm in re.finditer(
            r'class="bubble-grid__level-label"[^>]*>(.*?)</span>',
            chunk,
            re.DOTALL,
        ):
            levels.append(unescape(lm.group(1).strip()))
        card["levels"] = levels

        # Bubbles
        bubbles = []
        for bm in re.finditer(
            r'<div class="bubble-grid__bubble\s+bubble-grid__bubble--(active|inactive)"'
            r'([^>]*)>',
            chunk,
        ):
            state = bm.group(1)
            attrs = bm.group(2)
            bubble = {"active": state == "active"}
            if bubble["active"]:
                vm = re.search(r'data-value="(\d+)"', attrs)
                if vm:
                    bubble["value"] = int(vm.group(1))
            bubbles.append(bubble)
        card["bubbles"] = bubbles

        # Description
        m = re.search(
            r'class="bubble-grid__desc"[^>]*>\s*(.*?)\s*</p>',
            chunk,
            re.DOTALL,
        )
        if m:
            card["description"] = unescape(m.group(1).strip())

        cards.append(card)

    data["cards"] = cards
    return data


_BUBBLE_JS = """\
<script>
(function () {
  var BASE_CARD_WIDTH = 280, BASE_MIN = 28, BASE_MAX = 48, BASE_INACTIVE = 30;
  function sizeBubbles() {
    var cards = document.querySelectorAll('.bubble-grid__card');
    if (!cards.length) return;
    var activeBubbles = document.querySelectorAll('.bubble-grid__bubble--active[data-value]');
    var globalMax = 0;
    activeBubbles.forEach(function (b) {
      var v = parseFloat(b.getAttribute('data-value')) || 0;
      if (v > globalMax) globalMax = v;
    });
    if (globalMax === 0) return;
    cards.forEach(function (card) {
      var s = Math.min(2, Math.max(1, card.offsetWidth / BASE_CARD_WIDTH));
      var minPx = Math.round(BASE_MIN * s), maxPx = Math.round(BASE_MAX * s);
      card.querySelectorAll('.bubble-grid__bubble--active[data-value]').forEach(function (b) {
        var v = parseFloat(b.getAttribute('data-value')) || 0;
        b.style.setProperty('--bubble-size', Math.round(minPx + (v / globalMax) * (maxPx - minPx)) + 'px');
      });
      card.querySelectorAll('.bubble-grid__bubble--inactive').forEach(function (b) {
        b.style.setProperty('--bubble-size', Math.round(BASE_INACTIVE * s) + 'px');
      });
    });
  }
  sizeBubbles();
  var t; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(sizeBubbles, 80); });
}());
</script>"""


def render(data):
    parts = []
    parts.append(_heading.render_subheading(data["heading"]))
    parts.append("")
    parts.append('<div class="bubble-grid">')
    parts.append('  <div class="bubble-grid__cards">')

    for card in data["cards"]:
        parts.append("")
        parts.append('    <div class="bubble-grid__card reveal">')
        parts.append(
            f'      <h3 class="bubble-grid__title">'
            f'{escape(card["title"])}</h3>'
        )

        # Level labels
        parts.append('      <div class="bubble-grid__levels">')
        for level in card["levels"]:
            parts.append(
                f'        <span class="bubble-grid__level-label">'
                f'{escape(level)}</span>'
            )
        parts.append("      </div>")

        # Bubbles
        parts.append('      <div class="bubble-grid__bubbles">')
        for i, bubble in enumerate(card["bubbles"]):
            if i > 0:
                parts.append(
                    '        <span class="bubble-grid__arrow" '
                    'aria-hidden="true">&rarr;</span>'
                )
            if bubble["active"]:
                val = bubble["value"]
                parts.append(
                    f'        <div class="bubble-grid__bubble '
                    f'bubble-grid__bubble--active" data-value="{val}">'
                    f'<span class="bubble-grid__bubble-text">{val}%</span>'
                    f"</div>"
                )
            else:
                parts.append(
                    '        <div class="bubble-grid__bubble '
                    'bubble-grid__bubble--inactive">'
                    '<span class="bubble-grid__bubble-text">&mdash;</span>'
                    "</div>"
                )
        parts.append("      </div>")

        # Description
        parts.append(f'      <p class="bubble-grid__desc">')
        parts.append(f'        {escape(card["description"])}')
        parts.append("      </p>")
        parts.append("    </div>")

    parts.append("")
    parts.append("  </div>")
    parts.append("</div>")
    parts.append("")
    parts.append(_BUBBLE_JS)
    return "\n".join(parts)
