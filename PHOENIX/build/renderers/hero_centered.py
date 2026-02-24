"""
Renderer for the hero-centered component (02).

JSON schema:
{
  "label": "Intelligentia Professionalis",
  "heading": "Lorem Ipsum Dolor",
  "description": "Quisque porttitor arcu..."
}
"""

COMPONENT_NAME = "hero-centered"

import re
from html import escape, unescape


def extract(html):
    data = {}
    m = re.search(r'class="hero__label"[^>]*>(.*?)</p>', html, re.DOTALL)
    if m:
        data["label"] = unescape(m.group(1).strip())
    m = re.search(r'class="hero__heading"[^>]*>(.*?)</h1>', html, re.DOTALL)
    if m:
        data["heading"] = unescape(m.group(1).strip())
    m = re.search(r'class="hero__desc"[^>]*>\s*(.*?)\s*</p>', html, re.DOTALL)
    if m:
        data["description"] = unescape(m.group(1).strip())
    return data


def render(data):
    parts = []
    parts.append('<section class="hero reveal" aria-labelledby="hero-heading">')
    parts.append('  <div class="hero__inner">')
    parts.append(f'    <p class="hero__label">{escape(data["label"])}</p>')
    parts.append(f'    <h1 class="hero__heading" id="hero-heading">{escape(data["heading"])}</h1>')
    parts.append(f'    <p class="hero__desc">')
    parts.append(f'      {escape(data["description"])}')
    parts.append(f'    </p>')
    parts.append('  </div>')
    parts.append('</section>')
    return "\n".join(parts)
