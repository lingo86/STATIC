"""
Shared section-heading extraction and rendering.

The section-heading block appears at the top of every fragment
with a consistent BEM structure. Fields numeral and desc are optional.
"""

import re
from html import escape, unescape


def extract_heading(html):
    """Extract section heading data from fragment HTML."""
    data = {}

    m = re.search(
        r'class="section-heading__numeral"[^>]*>(.*?)</span>', html, re.DOTALL
    )
    if m:
        data["numeral"] = unescape(m.group(1).strip())

    m = re.search(
        r'class="section-heading__label"[^>]*>(.*?)</span>', html, re.DOTALL
    )
    if m:
        data["label"] = unescape(m.group(1).strip())

    m = re.search(
        r'class="section-heading__title"[^>]*>(.*?)</h2>', html, re.DOTALL
    )
    if m:
        data["title"] = unescape(m.group(1).strip())

    m = re.search(
        r'class="section-heading__desc"[^>]*>\s*(.*?)\s*</p>', html, re.DOTALL
    )
    if m:
        data["desc"] = unescape(m.group(1).strip())

    return data


def render_heading(data):
    """Render section heading HTML from data dict."""
    lines = []
    lines.append('<div class="section-heading reveal">')
    lines.append('  <div class="section-heading__top-row">')
    if data.get("numeral"):
        lines.append(
            f'    <span class="section-heading__numeral">'
            f'{escape(data["numeral"])}</span>'
        )
    lines.append(
        f'    <span class="section-heading__label">'
        f'{escape(data["label"])}</span>'
    )
    lines.append("  </div>")
    lines.append(
        f'  <h2 class="section-heading__title">'
        f'{escape(data["title"])}</h2>'
    )
    if data.get("desc"):
        lines.append(f'  <p class="section-heading__desc">')
        lines.append(f"    {escape(data['desc'])}")
        lines.append(f"  </p>")
    lines.append("</div>")
    return "\n".join(lines)


def extract_subheading(html):
    """Extract subsection heading data from fragment HTML."""
    data = {}

    m = re.search(
        r'class="subsection-heading__numeral"[^>]*>(.*?)</span>', html, re.DOTALL
    )
    if m:
        data["numeral"] = unescape(m.group(1).strip())

    m = re.search(
        r'class="subsection-heading__title"[^>]*>(.*?)</h3>', html, re.DOTALL
    )
    if m:
        data["title"] = unescape(m.group(1).strip())

    m = re.search(
        r'class="subsection-heading__desc"[^>]*>\s*(.*?)\s*</p>', html, re.DOTALL
    )
    if m:
        data["desc"] = unescape(m.group(1).strip())

    return data


def render_subheading(data):
    """Render subsection heading HTML from data dict."""
    lines = []
    lines.append('<div class="subsection-heading reveal">')
    lines.append('  <div class="subsection-heading__top-row">')
    if data.get("numeral"):
        lines.append(
            f'    <span class="subsection-heading__numeral">'
            f'{escape(data["numeral"])}</span>'
        )
    lines.append("  </div>")
    lines.append(
        f'  <h3 class="subsection-heading__title">'
        f'{escape(data["title"])}</h3>'
    )
    if data.get("desc"):
        lines.append(f'  <p class="subsection-heading__desc">')
        lines.append(f"    {escape(data['desc'])}")
        lines.append(f"  </p>")
    lines.append("</div>")
    return "\n".join(lines)
