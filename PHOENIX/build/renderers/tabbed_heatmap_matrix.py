"""
Renderer for the tabbed-heatmap-matrix component (19).

JSON schema:
{
  "heading": { ... },
  "tabs": [
    { "key": "praevalentia", "label": "Praevalentia" }
  ],
  "legend": [
    { "color": "#1a6b6b", "label": "Very High" }
  ],
  "data": {
    "praevalentia": {
      "columns": ["Iunior", "Medius", "Senior", "Lead"],
      "rows": [
        { "label": "Lorem Alpha", "values": [92, 88, 76, 58] }
      ]
    }
  }
}
"""

COMPONENT_NAME = "tabbed-heatmap-matrix"

import json
import re
from html import escape, unescape

from . import _heading, _js_data


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    # Tabs
    tabs = []
    for tm in re.finditer(
        r'<span class="heatmap__tab[^"]*"[^>]*data-view="([^"]*)"[^>]*>(.*?)</span>',
        html,
        re.DOTALL,
    ):
        tabs.append({
            "key": tm.group(1),
            "label": unescape(tm.group(2).strip()),
        })
    data["tabs"] = tabs

    # Legend
    legend = []
    for lm in re.finditer(
        r'<div class="heatmap__legend-item">(.*?)</div>',
        html,
        re.DOTALL,
    ):
        item_html = lm.group(1)
        item = {}
        cm = re.search(r'style="background:\s*([^"]+)"', item_html)
        if cm:
            item["color"] = cm.group(1).strip()
        else:
            # Handle border style for "absent"
            cm2 = re.search(r'style="([^"]*)"', item_html)
            if cm2:
                item["color"] = cm2.group(1).strip()
        tm = re.search(
            r'class="heatmap__legend-text"[^>]*>(.*?)</span>',
            item_html,
            re.DOTALL,
        )
        if tm:
            item["label"] = unescape(tm.group(1).strip())
        legend.append(item)
    data["legend"] = legend

    # HEATMAP_DATA from script
    raw = _js_data.extract_js_var(html, "HEATMAP_DATA")
    heatmap_data = {}
    if raw:
        for key, view in raw.items():
            heatmap_data[key] = {
                "columns": view.get("columns", []),
                "rows": [
                    {
                        "label": r.get("label", ""),
                        "values": r.get("values", []),
                    }
                    for r in view.get("rows", [])
                ],
            }
    data["data"] = heatmap_data
    return data


_HEATMAP_RENDER_JS = """\
function chipClass(v) {
  if (v === 0 || v === null) return 'absent';
  if (v < 20) return 'very-low';
  if (v < 40) return 'low';
  if (v < 60) return 'mid';
  if (v < 80) return 'high';
  return 'very-high';
}
function renderHeatmap(viewKey) {
  var data = HEATMAP_DATA[viewKey];
  if (!data) return;
  document.getElementById('heatmapHead').innerHTML =
    '<tr><th>Competentia</th>' +
    data.columns.map(function (c) { return '<th>' + c + '</th>'; }).join('') +
    '</tr>';
  var tbody = document.getElementById('heatmapBody');
  tbody.innerHTML = '';
  data.rows.forEach(function (row) {
    var tr = document.createElement('tr');
    var cells = '<td>' + row.label + '</td>';
    row.values.forEach(function (v) {
      cells += '<td><span class="hm-chip hm-chip--' + chipClass(v) + '"></span></td>';
    });
    tr.innerHTML = cells;
    tbody.appendChild(tr);
  });
}
document.getElementById('heatmapTabs').addEventListener('click', function (e) {
  var tab = e.target.closest('.heatmap__tab');
  if (!tab) return;
  document.querySelectorAll('.heatmap__tab').forEach(function (t) { t.classList.remove('heatmap__tab--active'); });
  tab.classList.add('heatmap__tab--active');
  renderHeatmap(tab.getAttribute('data-view'));
});"""


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="heatmap">')

    # Tabs
    parts.append('  <div class="heatmap__tabs" id="heatmapTabs">')
    for i, tab in enumerate(data["tabs"]):
        active = " heatmap__tab--active" if i == 0 else ""
        parts.append(
            f'    <span class="heatmap__tab{active}" '
            f'data-view="{escape(tab["key"])}">'
            f'{escape(tab["label"])}</span>'
        )
    parts.append("  </div>")
    parts.append("")

    # Table
    parts.append('  <table class="heatmap__matrix">')
    parts.append('    <thead id="heatmapHead"></thead>')
    parts.append('    <tbody id="heatmapBody"></tbody>')
    parts.append("  </table>")
    parts.append("")

    # Legend
    parts.append('  <div class="heatmap__legend reveal">')
    for item in data.get("legend", []):
        color = item.get("color", "#ccc")
        label = item.get("label", "")
        parts.append('    <div class="heatmap__legend-item">')
        parts.append(
            f'      <div class="heatmap__legend-swatch" '
            f'style="{color}"></div>'
            if ";" in color or "border" in color
            else f'      <div class="heatmap__legend-swatch" '
            f'style="background:{color}"></div>'
        )
        parts.append(
            f'      <span class="heatmap__legend-text">'
            f'{escape(label)}</span>'
        )
        parts.append("    </div>")
    parts.append("  </div>")
    parts.append("</div>")
    parts.append("")

    # JS
    default_key = data["tabs"][0]["key"] if data["tabs"] else "praevalentia"
    parts.append("<script>")
    parts.append(
        f"var HEATMAP_DATA = {json.dumps(data['data'], ensure_ascii=False)};"
    )
    parts.append("")
    parts.append(_HEATMAP_RENDER_JS)
    parts.append(f"renderHeatmap('{default_key}');")
    parts.append("</script>")
    return "\n".join(parts)
