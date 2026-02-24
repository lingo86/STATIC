"""
Renderer for the site-header component (01).
Chrome component — nav bar + breadcrumb bar.

JSON schema:
{
  "logo": "ingrid",
  "logo_dot": ".",
  "logo_suffix": "fyi",
  "links": [
    { "label": "Explore", "active": true },
    { "label": "Tools", "active": false }
  ],
  "cta": "Sign In",
  "breadcrumb": [
    { "label": "Categoria" },
    { "label": "Lorem Ipsum", "current": true }
  ]
}
"""

COMPONENT_NAME = "site-header"

import re
from html import escape, unescape


def extract(html):
    data = {}

    m = re.search(r'class="site-header__logo"[^>]*>(.*?)</span>', html, re.DOTALL)
    if m:
        raw = m.group(1)
        logo_m = re.search(r'^(.*?)<span', raw)
        data["logo"] = unescape(logo_m.group(1).strip()) if logo_m else ""
        dot_m = re.search(r'class="site-header__logo-dot"[^>]*>(.*?)</span>', raw, re.DOTALL)
        data["logo_dot"] = unescape(dot_m.group(1).strip()) if dot_m else "."
        suffix_m = re.search(r'</span>(.*?)$', raw)
        data["logo_suffix"] = unescape(suffix_m.group(1).strip()) if suffix_m else ""

    links = []
    for lm in re.finditer(r'<span class="site-header__link([^"]*)"[^>]*>\s*(.*?)\s*</span>', html, re.DOTALL):
        cls = lm.group(1)
        inner = re.sub(r'<span[^>]*>.*?</span>', '', lm.group(2), flags=re.DOTALL).strip()
        links.append({"label": unescape(inner), "active": "--active" in cls})
    data["links"] = links

    m = re.search(r'class="site-header__cta"[^>]*>(.*?)</span>', html, re.DOTALL)
    data["cta"] = unescape(m.group(1).strip()) if m else ""

    breadcrumb = []
    for bm in re.finditer(r'<span(?:\s+class="(site-header__breadcrumb-current)")?[^>]*>(.*?)</span>', html[html.find("breadcrumb-bar"):] if "breadcrumb-bar" in html else "", re.DOTALL):
        cls = bm.group(1) or ""
        text = unescape(bm.group(2).strip())
        if "breadcrumb-sep" not in bm.group(0) and text:
            breadcrumb.append({"label": text, "current": "current" in cls})
    data["breadcrumb"] = breadcrumb

    return data


def render(data):
    parts = []
    parts.append('<div class="site-header">')
    parts.append('  <nav class="site-header__nav" id="siteHeaderNav" role="banner">')
    parts.append('    <div class="site-header__left">')
    parts.append(
        f'      <span class="site-header__logo">{escape(data.get("logo", "ingrid"))}'
        f'<span class="site-header__logo-dot">{escape(data.get("logo_dot", "."))}</span>'
        f'{escape(data.get("logo_suffix", "fyi"))}</span>'
    )
    if data.get("links"):
        parts.append('      <div class="site-header__links">')
        for link in data["links"]:
            active = " site-header__link--active" if link.get("active") else ""
            parts.append(
                f'        <span class="site-header__link{active}">'
                f'{escape(link["label"])} '
                f'<span class="site-header__link-arrow">&#9662;</span>'
                f'</span>'
            )
        parts.append('      </div>')
    parts.append('    </div>')
    parts.append(f'    <span class="site-header__cta">{escape(data.get("cta", ""))}</span>')
    parts.append('  </nav>')
    if data.get("breadcrumb"):
        parts.append('  <div class="site-header__breadcrumb-bar">')
        parts.append('    <div class="site-header__breadcrumb">')
        for i, crumb in enumerate(data["breadcrumb"]):
            if i > 0:
                parts.append('      <span class="site-header__breadcrumb-sep">/</span>')
            if crumb.get("current"):
                parts.append(f'      <span class="site-header__breadcrumb-current">{escape(crumb["label"])}</span>')
            else:
                parts.append(f'      <span>{escape(crumb["label"])}</span>')
        parts.append('    </div>')
        parts.append('  </div>')
    parts.append('</div>')
    return "\n".join(parts)
