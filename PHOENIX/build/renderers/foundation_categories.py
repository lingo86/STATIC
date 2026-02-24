"""
Renderer for the foundation-categories component (08).

JSON schema:
{
  "heading": { ... },
  "stats": [
    { "value": "847", "label": "Positiones Analysatae" }
  ],
  "intro": "Lorem ipsum dolor sit amet...",
  "categories": [
    {
      "title": "Architectura Structuralis",
      "accent": "",
      "skills": [
        { "name": "Lorem Primum", "percentage": 88 }
      ]
    }
  ]
}

accent values: "" (default/moss), "rust", "signal"
"""

COMPONENT_NAME = "foundation-categories"

import re
from html import escape, unescape

from . import _heading


def _fmt_pct(val):
    return f"{val:g}"


def extract(html):
    data = {}
    data["heading"] = _heading.extract_heading(html)

    # Stats strip
    stats = []
    stat_chunks = re.split(r'<div class="foundation__stat">', html)
    for chunk in stat_chunks[1:]:
        stat = {}
        vm = re.search(
            r'class="foundation__stat-value"[^>]*>(.*?)</span>',
            chunk,
            re.DOTALL,
        )
        if vm:
            stat["value"] = unescape(vm.group(1).strip())
        lm = re.search(
            r'class="foundation__stat-label"[^>]*>(.*?)</span>',
            chunk,
            re.DOTALL,
        )
        if lm:
            stat["label"] = unescape(lm.group(1).strip())
        stats.append(stat)
    data["stats"] = stats

    # Intro text
    m = re.search(
        r'class="foundation__intro[^"]*"[^>]*>\s*(.*?)\s*</p>',
        html,
        re.DOTALL,
    )
    if m:
        data["intro"] = unescape(m.group(1).strip())

    # Categories
    categories = []
    cat_chunks = re.split(r'<div class="foundation__category\s+reveal">', html)[1:]
    for chunk in cat_chunks:
        cat = {}
        # Accent variant
        am = re.search(r'class="foundation__category-accent([^"]*)"', chunk)
        accent = ""
        if am:
            cls = am.group(1)
            if "--rust" in cls:
                accent = "rust"
            elif "--signal" in cls:
                accent = "signal"
        cat["accent"] = accent

        tm = re.search(
            r'class="foundation__category-title"[^>]*>(.*?)</h3>',
            chunk,
            re.DOTALL,
        )
        if tm:
            cat["title"] = unescape(tm.group(1).strip())

        skills = []
        for skm in re.finditer(
            r'<div class="foundation__skill">(.*?)</div>',
            chunk,
            re.DOTALL,
        ):
            skill = {}
            nm = re.search(
                r'class="foundation__skill-name"[^>]*>(.*?)</span>',
                skm.group(1),
                re.DOTALL,
            )
            if nm:
                skill["name"] = unescape(nm.group(1).strip())
            pm = re.search(
                r'class="foundation__skill-pct"[^>]*>(.*?)</span>',
                skm.group(1),
                re.DOTALL,
            )
            if pm:
                pct_text = pm.group(1).strip().replace("%", "")
                skill["percentage"] = float(pct_text)
            skills.append(skill)
        cat["skills"] = skills
        categories.append(cat)

    data["categories"] = categories
    return data


def render(data):
    parts = []
    parts.append(_heading.render_heading(data["heading"]))
    parts.append("")
    parts.append('<div class="foundation">')
    parts.append("")

    # Stats strip
    if data.get("stats"):
        parts.append('  <div class="foundation__stats reveal">')
        for stat in data["stats"]:
            parts.append('    <div class="foundation__stat">')
            parts.append(
                f'      <span class="foundation__stat-value">'
                f'{escape(stat["value"])}</span>'
            )
            parts.append(
                f'      <span class="foundation__stat-label">'
                f'{escape(stat["label"])}</span>'
            )
            parts.append("    </div>")
        parts.append("  </div>")
        parts.append("")

    # Intro
    if data.get("intro"):
        parts.append(
            f'  <p class="foundation__intro reveal">'
        )
        parts.append(f"    {escape(data['intro'])}")
        parts.append("  </p>")
        parts.append("")

    # Categories
    for cat in data["categories"]:
        accent_cls = ""
        if cat.get("accent"):
            accent_cls = f' foundation__category-accent--{cat["accent"]}'
        parts.append('  <div class="foundation__category reveal">')
        parts.append('    <div class="foundation__category-header">')
        parts.append(
            f'      <div class="foundation__category-accent{accent_cls}"></div>'
        )
        parts.append(
            f'      <h3 class="foundation__category-title">'
            f'{escape(cat["title"])}</h3>'
        )
        parts.append("    </div>")
        parts.append('    <div class="foundation__skills">')
        for skill in cat["skills"]:
            pct = _fmt_pct(skill["percentage"])
            parts.append('      <div class="foundation__skill">')
            parts.append(
                f'        <span class="foundation__skill-name">'
                f'{escape(skill["name"])}</span>'
            )
            parts.append(
                f'        <span class="foundation__skill-pct">{pct}%</span>'
            )
            parts.append("      </div>")
        parts.append("    </div>")
        parts.append("  </div>")
        parts.append("")

    parts.append("</div>")
    return "\n".join(parts)
