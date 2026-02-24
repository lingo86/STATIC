"""
Renderer for the filtered-taxonomy-browser component (17).

JSON schema:
{
  "heading": { ... },
  "filters": [
    {
      "label": "Stratum",
      "id": "taxoLayerFilters",
      "attr": "data-layer",
      "options": [
        { "key": "all", "label": "Omnes" }
      ]
    }
  ],
  "data": {
    "all|all": [
      {
        "accent": "linear-gradient(to bottom, #1a6b6b, #4a6741)",
        "overline": "Genus I",
        "title": "Architectura Lorem",
        "subs": [
          { "name": "Sub-genus Alpha", "percentage": 92, "badge": "very-high", "tag": "Nucleus" }
        ]
      }
    ]
  }
}
"""

COMPONENT_NAME = "filtered-taxonomy-browser"

import json
import re
from html import escape, unescape

from . import _heading, _js_data


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    # Filter groups from HTML
    filters = []
    for fg in re.finditer(
        r'<div class="taxo-browser__filter-group">(.*?)</div>\s*</div>',
        html,
        re.DOTALL,
    ):
        group_html = fg.group(0)
        filt = {}
        lm = re.search(
            r'class="taxo-browser__filter-label"[^>]*>(.*?)</span>',
            group_html,
            re.DOTALL,
        )
        if lm:
            filt["label"] = unescape(lm.group(1).strip())

        # Filter options container id
        id_m = re.search(r'id="([^"]*)"', group_html)
        if id_m:
            filt["id"] = id_m.group(1)

        # Determine the data attribute name
        options = []
        for om in re.finditer(
            r'<span class="taxo-browser__option[^"]*"([^>]*)>(.*?)</span>',
            group_html,
            re.DOTALL,
        ):
            attrs = om.group(1)
            label_text = unescape(om.group(2).strip())
            # Extract data-xxx attribute
            dm = re.search(r'data-(\w+)="([^"]*)"', attrs)
            if dm:
                if "attr" not in filt:
                    filt["attr"] = f"data-{dm.group(1)}"
                options.append({"key": dm.group(2), "label": label_text})
        filt["options"] = options
        filters.append(filt)

    data["filters"] = filters

    # TAXO_DATA from script
    raw = _js_data.extract_js_var(html, "TAXO_DATA")
    taxo_data = {}
    if raw:
        for key, cards in raw.items():
            taxo_data[key] = [
                {
                    "accent": c.get("accent", ""),
                    "overline": c.get("overline", ""),
                    "title": c.get("title", ""),
                    "subs": [
                        {
                            "name": s.get("name", ""),
                            "percentage": float(s.get("pct", 0)),
                            "badge": s.get("badge", "mid"),
                            "tag": s.get("tag", ""),
                        }
                        for s in c.get("subs", [])
                    ],
                }
                for c in cards
            ]
    data["data"] = taxo_data
    return data


_TAXO_RENDER_JS = """\
function renderTaxoGrid(layer, level) {
  var key = layer + '|' + level;
  var data = TAXO_DATA[key] || [];
  var grid = document.getElementById('taxoGrid');
  grid.innerHTML = '';
  if (!data.length) {
    grid.innerHTML = '<p class="taxo-browser__empty">Nullae categoriae inventae pro hac combinatione filtrorum.</p>';
    return;
  }
  data.forEach(function (card) {
    var el = document.createElement('div');
    el.className = 'taxo-card reveal visible';
    var subsHtml = card.subs.map(function (s) {
      return '<div class="taxo-card__sub">' +
        '<span class="taxo-card__sub-name">' + s.name + '</span>' +
        '<div class="taxo-card__sub-tags">' +
          '<span class="badge badge--' + s.badge + '">' + s.pct + '%</span>' +
          '<span class="tag tag--outline">' + s.tag + '</span>' +
        '</div></div>';
    }).join('');
    el.innerHTML =
      '<div class="taxo-card__accent" style="background:' + card.accent + '"></div>' +
      '<div class="taxo-card__header">' +
        '<p class="taxo-card__overline">' + card.overline + '</p>' +
        '<h3 class="taxo-card__title">' + card.title + '</h3>' +
      '</div>' +
      '<div class="taxo-card__subs">' + subsHtml + '</div>';
    grid.appendChild(el);
  });
}
var currentLayer = 'all', currentLevel = 'all';
function activateFilter(container, opt) {
  container.querySelectorAll('.taxo-browser__option').forEach(function (o) { o.classList.remove('taxo-browser__option--active'); });
  opt.classList.add('taxo-browser__option--active');
}"""


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="taxo-browser">')

    # Filters
    parts.append('  <div class="taxo-browser__filters reveal">')
    for filt in data["filters"]:
        parts.append('    <div class="taxo-browser__filter-group">')
        parts.append(
            f'      <span class="taxo-browser__filter-label">'
            f'{escape(filt["label"])}</span>'
        )
        attr_name = filt.get("attr", "data-layer")
        # Extract just the attribute suffix (data-layer -> layer)
        attr_suffix = attr_name.replace("data-", "")
        parts.append(
            f'      <div class="taxo-browser__filter-options" '
            f'id="{escape(filt["id"])}">'
        )
        for j, opt in enumerate(filt["options"]):
            active = " taxo-browser__option--active" if j == 0 else ""
            parts.append(
                f'        <span class="taxo-browser__option{active}" '
                f'{attr_name}="{escape(opt["key"])}">'
                f'{escape(opt["label"])}</span>'
            )
        parts.append("      </div>")
        parts.append("    </div>")
    parts.append("  </div>")
    parts.append("")
    parts.append('  <div class="taxo-browser__grid" id="taxoGrid"></div>')
    parts.append("</div>")
    parts.append("")

    # Build JS data (convert percentage -> pct for JS compat)
    js_data = {}
    for key, cards in data["data"].items():
        js_data[key] = [
            {
                "accent": c["accent"],
                "overline": c["overline"],
                "title": c["title"],
                "subs": [
                    {
                        "name": s["name"],
                        "pct": s["percentage"],
                        "badge": s["badge"],
                        "tag": s["tag"],
                    }
                    for s in c["subs"]
                ],
            }
            for c in cards
        ]

    # Build filter event listener JS
    filter_listeners = []
    for filt in data["filters"]:
        fid = filt["id"]
        attr_suffix = filt.get("attr", "data-layer").replace("data-", "")
        var_name = (
            "currentLayer" if "layer" in attr_suffix.lower()
            else "currentLevel"
        )
        filter_listeners.append(
            f"document.getElementById('{fid}').addEventListener('click', function (e) {{\n"
            f"  var opt = e.target.closest('.taxo-browser__option');\n"
            f"  if (!opt) return;\n"
            f"  activateFilter(this, opt);\n"
            f"  {var_name} = opt.getAttribute('{filt['attr']}');\n"
            f"  renderTaxoGrid(currentLayer, currentLevel);\n"
            f"}});"
        )

    parts.append("<script>")
    parts.append(
        f"var TAXO_DATA = {json.dumps(js_data, ensure_ascii=False)};"
    )
    parts.append("")
    parts.append(_TAXO_RENDER_JS)
    for listener in filter_listeners:
        parts.append(listener)
    parts.append("renderTaxoGrid('all', 'all');")
    parts.append("</script>")
    return "\n".join(parts)
