"""
Renderer for the micro-card-grid component (13).

JSON schema:
{
  "heading": { "numeral?": "VIII.1", "title": "...", "desc?": "..." },
  "items": [
    { "name": "Lorem Alpha", "percentage": 92 }
  ]
}

Uses subsection-heading. JS renders cards from data.
"""

COMPONENT_NAME = "micro-card-grid"

import json
import re
from html import escape, unescape

from . import _heading, _js_data


def _fmt_pct(val):
    return f"{val:g}"


def extract(html):
    data = {}
    data["heading"] = _heading.extract_subheading(html)

    # Parse MICRO_DATA from script block
    raw = _js_data.extract_js_var(html, "MICRO_DATA")
    items = []
    if raw:
        for entry in raw:
            items.append({
                "name": entry.get("name", ""),
                "percentage": float(entry.get("pct", 0)),
            })
    data["items"] = items
    return data


_MICRO_RENDER_JS = """\
(function () {
  var container = document.getElementById('microGridCards');
  MICRO_DATA.forEach(function (d) {
    var card = document.createElement('div');
    card.className = 'micro-card reveal';
    card.innerHTML =
      '<div class="micro-card__top">' +
        '<span class="micro-card__name">' + d.name + '</span>' +
        '<span class="micro-card__pct">' + d.pct + '%</span>' +
      '</div>' +
      '<div class="micro-card__bar"><div class="micro-card__bar-fill" style="width:' + d.pct + '%"></div></div>';
    container.appendChild(card);
  });
}());"""


def render(data):
    parts = []
    parts.append(_heading.render_subheading(data["heading"]))
    parts.append("")
    parts.append('<div class="micro-grid">')
    parts.append('  <div class="micro-grid__cards" id="microGridCards"></div>')
    parts.append("</div>")
    parts.append("")

    # Build JS data
    js_items = [
        {"name": item["name"], "pct": item["percentage"]}
        for item in data["items"]
    ]
    parts.append("<script>")
    parts.append(f"var MICRO_DATA = {json.dumps(js_items, ensure_ascii=False)};")
    parts.append("")
    parts.append(_MICRO_RENDER_JS)
    parts.append("</script>")
    return "\n".join(parts)
