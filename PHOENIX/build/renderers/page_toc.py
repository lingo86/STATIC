"""
Renderer for the page-toc component (03).

JSON schema:
{
  "label": "Contents",
  "sections": [
    {
      "numeral": "I",
      "title": "Anatomia Competentiae",
      "scroll_to": "section-i",
      "subsections": [
        { "numeral": "1", "title": "Fundamenta", "scroll_to": "sub-1-1" }
      ]
    }
  ]
}
"""

COMPONENT_NAME = "page-toc"

import re
from html import escape, unescape


def extract(html):
    data = {}
    m = re.search(r'class="page-toc__label"[^>]*>(.*?)</p>', html, re.DOTALL)
    data["label"] = unescape(m.group(1).strip()) if m else "Contents"

    sections = []
    section_chunks = re.split(r'<span class="page-toc__item"', html)[1:]

    for chunk in section_chunks:
        section = {}
        m = re.search(r'data-scroll-to="([^"]*)"', chunk)
        if m:
            section["scroll_to"] = m.group(1)
        m = re.search(r'class="page-toc__numeral"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            section["numeral"] = unescape(m.group(1).strip())
        m = re.search(r'class="page-toc__title"[^>]*>(.*?)</span>', chunk, re.DOTALL)
        if m:
            section["title"] = unescape(m.group(1).strip())

        subsections = []
        for sm in re.finditer(r'<span class="page-toc__subitem"(.*?)</span>\s*</span>', chunk, re.DOTALL):
            sub = {}
            inner = sm.group(1)
            ms = re.search(r'data-scroll-to="([^"]*)"', inner)
            if ms:
                sub["scroll_to"] = ms.group(1)
            ms = re.search(r'class="page-toc__subnumeral"[^>]*>(.*?)</span>', inner, re.DOTALL)
            if ms:
                sub["numeral"] = unescape(ms.group(1).strip())
            ms = re.search(r'class="page-toc__subtitle"[^>]*>(.*?)</span>', inner, re.DOTALL)
            if ms:
                sub["title"] = unescape(ms.group(1).strip())
            subsections.append(sub)
        section["subsections"] = subsections
        sections.append(section)

    data["sections"] = sections
    return data


def render(data):
    parts = []
    parts.append('<nav class="page-toc reveal" aria-label="Table of Contents">')
    parts.append(f'  <p class="page-toc__label">{escape(data.get("label", "Contents"))}</p>')
    parts.append('  <ul class="page-toc__list">')

    for sec in data["sections"]:
        parts.append("    <li>")
        parts.append(f'      <span class="page-toc__item" data-scroll-to="{escape(sec["scroll_to"])}">')
        parts.append(f'        <span class="page-toc__numeral">{escape(sec["numeral"])}</span>')
        parts.append(f'        <span class="page-toc__title">{escape(sec["title"])}</span>')
        parts.append("      </span>")
        if sec.get("subsections"):
            parts.append('      <ul class="page-toc__sublist">')
            for sub in sec["subsections"]:
                parts.append("        <li>")
                parts.append(f'          <span class="page-toc__subitem" data-scroll-to="{escape(sub["scroll_to"])}">')
                parts.append(f'            <span class="page-toc__subnumeral">{escape(sub["numeral"])}</span>')
                parts.append(f'            <span class="page-toc__subtitle">{escape(sub["title"])}</span>')
                parts.append("          </span>")
                parts.append("        </li>")
            parts.append("      </ul>")
        parts.append("    </li>")

    parts.append("  </ul>")
    parts.append("</nav>")
    return "\n".join(parts)
