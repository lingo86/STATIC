"""
Helper to extract JavaScript data variables from <script> blocks.

Used by renderers for JS-rendered components (13, 14, 16, 17, 19)
where the content data lives in JS variables like MICRO_DATA, BAR_DATA, etc.
"""

import json
import re


def extract_js_var(html, var_name):
    """Extract a JS variable from a <script> block and parse as Python object.

    Finds `var VAR_NAME = <value>;` in the HTML, converts the JS literal
    to valid JSON, and returns the parsed Python object.
    """
    pattern = rf"var\s+{re.escape(var_name)}\s*=\s*"
    m = re.search(pattern, html)
    if not m:
        return None

    start = m.end()
    # Find matching end by tracking brace/bracket depth
    depth = 0
    in_string = None
    i = start
    n = len(html)
    while i < n:
        c = html[i]
        if in_string:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == in_string:
                in_string = None
        else:
            if c in ("'", '"'):
                in_string = c
            elif c in ("{", "["):
                depth += 1
            elif c in ("}", "]"):
                depth -= 1
                if depth == 0:
                    i += 1
                    break
        i += 1

    js_text = html[start:i]
    json_text = _js_to_json(js_text)
    return json.loads(json_text)


def extract_js_scalar(html, var_name):
    """Extract a simple scalar JS variable (number, string, bool)."""
    pattern = rf"var\s+{re.escape(var_name)}\s*=\s*([^;]+);"
    m = re.search(pattern, html)
    if not m:
        return None
    val = m.group(1).strip()
    try:
        return json.loads(val)
    except json.JSONDecodeError:
        return val


def to_js_obj(data, indent=2):
    """Convert Python object to indented JS object literal string."""
    return json.dumps(data, indent=indent, ensure_ascii=False)


def _js_to_json(js_text):
    """Convert a JS object/array literal to valid JSON."""
    result = []
    i = 0
    n = len(js_text)

    while i < n:
        c = js_text[i]

        # Single-quoted string -> double-quoted
        if c == "'":
            result.append('"')
            i += 1
            while i < n and js_text[i] != "'":
                if js_text[i] == "\\" and i + 1 < n:
                    if js_text[i + 1] == "'":
                        result.append("'")
                        i += 2
                    else:
                        result.append(js_text[i : i + 2])
                        i += 2
                elif js_text[i] == '"':
                    result.append('\\"')
                    i += 1
                else:
                    result.append(js_text[i])
                    i += 1
            result.append('"')
            if i < n:
                i += 1
            continue

        # Double-quoted string -> pass through
        if c == '"':
            result.append(c)
            i += 1
            while i < n and js_text[i] != '"':
                if js_text[i] == "\\" and i + 1 < n:
                    result.append(js_text[i : i + 2])
                    i += 2
                else:
                    result.append(js_text[i])
                    i += 1
            if i < n:
                result.append(js_text[i])
                i += 1
            continue

        result.append(c)
        i += 1

    text = "".join(result)

    # Quote unquoted object keys (word chars before colon, after { or ,)
    text = re.sub(
        r"(?<=[{,\n])\s*(\w+)\s*:", lambda m: f' "{m.group(1)}": ', text
    )

    # Remove trailing commas before } or ]
    text = re.sub(r",\s*([}\]])", r"\1", text)

    return text
