"""
Renderer for the filtered-bar-chart component (14).

JSON schema:
{
  "heading": { "numeral?": "IX.1", "title": "...", "desc?": "..." },
  "tabs": [
    { "key": "omnes", "label": "Omnes" }
  ],
  "data": {
    "omnes": [
      { "label": "Lorem Primum", "percentage": 88 }
    ]
  }
}

Uses subsection-heading. JS renders bar rows from data.
First tab is the default active tab.
"""

COMPONENT_NAME = "filtered-bar-chart"

import json
import re
from html import escape, unescape

from . import _heading, _js_data


def extract(html):
    data = {}
    data["heading"] = _heading.extract_subheading(html)

    # Tabs from HTML
    tabs = []
    for tm in re.finditer(
        r'<span class="bar-chart__tab[^"]*"[^>]*data-filter="([^"]*)"[^>]*>(.*?)</span>',
        html,
        re.DOTALL,
    ):
        tabs.append({
            "key": tm.group(1),
            "label": unescape(tm.group(2).strip()),
        })
    data["tabs"] = tabs

    # Parse BAR_DATA from script
    raw = _js_data.extract_js_var(html, "BAR_DATA")
    bar_data = {}
    if raw:
        for key, rows in raw.items():
            bar_data[key] = [
                {"label": r.get("label", ""), "percentage": float(r.get("pct", 0))}
                for r in rows
            ]
    data["data"] = bar_data
    return data


_BAR_RENDER_JS = """\
function renderBars(filter) {
  var container = document.getElementById('barChartRows');
  var data = BAR_DATA[filter] || BAR_DATA[Object.keys(BAR_DATA)[0]];
  container.innerHTML = '';
  data.forEach(function (d) {
    var row = document.createElement('div');
    row.className = 'bar-chart__row';
    row.innerHTML =
      '<span class="bar-chart__label">' + d.label + '</span>' +
      '<div class="bar-chart__track"><div class="bar-chart__fill" style="width:' + d.pct + '%"></div></div>' +
      '<span class="bar-chart__value">' + d.pct + '%</span>';
    container.appendChild(row);
  });
}
document.getElementById('barChartTabs').addEventListener('click', function (e) {
  var tab = e.target.closest('.bar-chart__tab');
  if (!tab) return;
  document.querySelectorAll('.bar-chart__tab').forEach(function (t) { t.classList.remove('bar-chart__tab--active'); });
  tab.classList.add('bar-chart__tab--active');
  renderBars(tab.getAttribute('data-filter'));
});"""


def render(data):
    parts = []
    parts.append(_heading.render_subheading(data["heading"]))
    parts.append("")
    parts.append('<div class="bar-chart">')

    # Tabs
    parts.append('  <div class="bar-chart__tabs" id="barChartTabs">')
    for i, tab in enumerate(data["tabs"]):
        active = " bar-chart__tab--active" if i == 0 else ""
        parts.append(
            f'    <span class="bar-chart__tab{active}" '
            f'data-filter="{escape(tab["key"])}">'
            f'{escape(tab["label"])}</span>'
        )
    parts.append("  </div>")
    parts.append('  <div class="bar-chart__rows" id="barChartRows"></div>')
    parts.append("</div>")
    parts.append("")

    # Build JS data (convert percentage -> pct for JS compat)
    js_data = {}
    for key, rows in data["data"].items():
        js_data[key] = [
            {"label": r["label"], "pct": r["percentage"]}
            for r in rows
        ]

    default_key = data["tabs"][0]["key"] if data["tabs"] else "all"
    parts.append("<script>")
    parts.append(f"var BAR_DATA = {json.dumps(js_data, ensure_ascii=False)};")
    parts.append("")
    parts.append(_BAR_RENDER_JS)
    parts.append(f"renderBars('{default_key}');")
    parts.append("</script>")
    return "\n".join(parts)
