"""
Renderer for the grouped-rows component (07).

JSON schema:
{
  "heading": { ... },
  "groups": [
    {
      "title": "Lingua Programmandi",
      "count": "4 elementa",
      "rows": [
        { "title": "Lorem Framework Alpha", "percentage": 72, "tags": [ {"label":"Primarius","style":"signal"} ] }
      ]
    }
  ]
}
"""

COMPONENT_NAME = "grouped-rows"

import re
from html import escape, unescape

from . import _heading


def _fmt_pct(val):
    return f"{val:g}"


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    groups = []
    group_chunks = re.split(r'<div class="grouped-rows__group\b', html)[1:]
    for gchunk in group_chunks:
        group = {}
        m = re.search(r'class="grouped-rows__group-title"[^>]*>(.*?)</h3>', gchunk, re.DOTALL)
        if m:
            group["title"] = unescape(m.group(1).strip())
        m = re.search(r'class="grouped-rows__group-count"[^>]*>(.*?)</span>', gchunk, re.DOTALL)
        if m:
            group["count"] = unescape(m.group(1).strip())

        rows = []
        row_chunks = re.split(r'<div class="grouped-rows__row"', gchunk)[1:]
        for rchunk in row_chunks:
            row = {}
            m = re.search(r'class="grouped-rows__row-title"[^>]*>(.*?)</span>', rchunk, re.DOTALL)
            if m:
                row["title"] = unescape(m.group(1).strip())
            m = re.search(r'class="grouped-rows__row-pct"[^>]*>(.*?)</span>', rchunk, re.DOTALL)
            if m:
                pct_text = m.group(1).strip().replace("%", "")
                row["percentage"] = float(pct_text)
            tags = []
            for tm in re.finditer(r'class="tag\s+tag--([\w-]+)"[^>]*>(.*?)</span>', rchunk, re.DOTALL):
                tags.append({"label": unescape(tm.group(2).strip()), "style": tm.group(1)})
            row["tags"] = tags
            rows.append(row)
        group["rows"] = rows
        groups.append(group)

    data["groups"] = groups
    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="grouped-rows">')

    for group in data["groups"]:
        parts.append("")
        parts.append('  <div class="grouped-rows__group reveal">')
        parts.append('    <div class="grouped-rows__group-header">')
        parts.append(f'      <h3 class="grouped-rows__group-title">{escape(group["title"])}</h3>')
        if group.get("count"):
            parts.append(f'      <span class="grouped-rows__group-count">{escape(group["count"])}</span>')
        parts.append('    </div>')
        parts.append('    <div class="grouped-rows__items">')
        for row in group["rows"]:
            pct = _fmt_pct(row["percentage"])
            parts.append('      <div class="grouped-rows__row">')
            parts.append(f'        <span class="grouped-rows__row-title">{escape(row["title"])}</span>')
            parts.append(f'        <span class="grouped-rows__row-pct">{pct}%</span>')
            if row.get("tags"):
                parts.append('        <div class="grouped-rows__row-tags">')
                for tag in row["tags"]:
                    parts.append(f'          <span class="tag tag--{tag["style"]}">{escape(tag["label"])}</span>')
                parts.append('        </div>')
            parts.append('      </div>')
        parts.append('    </div>')
        parts.append('  </div>')

    parts.append("")
    parts.append('</div>')
    return "\n".join(parts)
