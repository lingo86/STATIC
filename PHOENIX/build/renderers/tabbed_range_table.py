"""
Renderer for the tabbed-range-table component (16).

JSON schema:
{
  "heading": { ... },
  "tabs": [
    { "key": "all", "label": "Omnes" }
  ],
  "scale_max": 70,
  "columns": ["Regio", "Intervallum", "Medianum"],
  "data": {
    "all": [
      { "label": "Urbs Alpha", "min": 12, "max": 65, "median": 28 }
    ]
  }
}
"""

COMPONENT_NAME = "tabbed-range-table"

import json
import re
from html import escape, unescape

from . import _heading, _js_data


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    # Tabs from HTML
    tabs = []
    for tm in re.finditer(
        r'<span class="range-table__tab[^"]*"[^>]*data-tab="([^"]*)"[^>]*>(.*?)</span>',
        html,
        re.DOTALL,
    ):
        tabs.append({
            "key": tm.group(1),
            "label": unescape(tm.group(2).strip()),
        })
    data["tabs"] = tabs

    # Column headers
    columns = []
    head_m = re.search(
        r'<thead[^>]*>(.*?)</thead>', html, re.DOTALL
    )
    if head_m:
        for th in re.finditer(r'<th>(.*?)</th>', head_m.group(1), re.DOTALL):
            columns.append(unescape(th.group(1).strip()))
    data["columns"] = columns

    # SCALE_MAX
    scale_max = _js_data.extract_js_scalar(html, "SCALE_MAX")
    data["scale_max"] = scale_max if scale_max is not None else 100

    # RANGE_DATA
    raw = _js_data.extract_js_var(html, "RANGE_DATA")
    range_data = {}
    if raw:
        for key, rows in raw.items():
            range_data[key] = [
                {
                    "label": r.get("label", ""),
                    "min": r.get("min", 0),
                    "max": r.get("max", 0),
                    "median": r.get("median", 0),
                }
                for r in rows
            ]
    data["data"] = range_data
    return data


_RANGE_RENDER_JS = """\
function renderRange(filter) {
  var tbody = document.getElementById('rangeTableBody');
  var data = RANGE_DATA[filter] || RANGE_DATA[Object.keys(RANGE_DATA)[0]];
  tbody.innerHTML = '';
  data.forEach(function (d) {
    var minPct = (d.min / SCALE_MAX * 100).toFixed(1);
    var maxPct = (d.max / SCALE_MAX * 100).toFixed(1);
    var medPct = (d.median / SCALE_MAX * 100).toFixed(1);
    var width = ((d.max - d.min) / SCALE_MAX * 100).toFixed(1);
    var tr = document.createElement('tr');
    tr.innerHTML =
      '<td class="range-table__row-label">' + d.label + '</td>' +
      '<td><div class="range-table__range">' +
        '<div class="range-table__range-track"></div>' +
        '<div class="range-table__range-bar" style="left:' + minPct + '%;width:' + width + '%"></div>' +
        '<div class="range-table__range-median" style="left:' + medPct + '%"></div>' +
      '</div></td>' +
      '<td class="range-table__row-value">' + d.median + 'L</td>';
    tbody.appendChild(tr);
  });
}
document.getElementById('rangeTableTabs').addEventListener('click', function (e) {
  var tab = e.target.closest('.range-table__tab');
  if (!tab) return;
  document.querySelectorAll('.range-table__tab').forEach(function (t) { t.classList.remove('range-table__tab--active'); });
  tab.classList.add('range-table__tab--active');
  renderRange(tab.getAttribute('data-tab'));
});"""


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="range-table">')

    # Tabs
    parts.append('  <div class="range-table__tabs" id="rangeTableTabs">')
    for i, tab in enumerate(data["tabs"]):
        active = " range-table__tab--active" if i == 0 else ""
        parts.append(
            f'    <span class="range-table__tab{active}" '
            f'data-tab="{escape(tab["key"])}">'
            f'{escape(tab["label"])}</span>'
        )
    parts.append("  </div>")

    # Table
    parts.append('  <table class="range-table__grid">')
    parts.append('    <thead class="range-table__head"><tr>')
    for col in data.get("columns", ["Regio", "Intervallum", "Medianum"]):
        parts.append(f"      <th>{escape(col)}</th>")
    parts.append("    </tr></thead>")
    parts.append(
        '    <tbody class="range-table__body" id="rangeTableBody"></tbody>'
    )
    parts.append("  </table>")
    parts.append("</div>")
    parts.append("")

    # JS
    scale_max = data.get("scale_max", 100)
    default_key = data["tabs"][0]["key"] if data["tabs"] else "all"
    parts.append("<script>")
    parts.append(
        f"var RANGE_DATA = {json.dumps(data['data'], ensure_ascii=False)};"
    )
    parts.append(f"var SCALE_MAX = {scale_max};")
    parts.append("")
    parts.append(_RANGE_RENDER_JS)
    parts.append(f"renderRange('{default_key}');")
    parts.append("</script>")
    return "\n".join(parts)
