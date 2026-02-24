#!/usr/bin/env python3
"""
Re-renders fragment HTML from the embedded JSON data block.

Opens the fragment file, reads the JSON between DATA:BEGIN / DATA:END,
calls the appropriate component renderer, and replaces the HTML between
RENDERED:BEGIN / RENDERED:END.

Usage:
    python render_fragment.py <fragment.html>              # render one file
    python render_fragment.py --all                        # render all fragments
    python render_fragment.py --profile frontend-development  # render one profile
"""

import json
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
PROFILES_DIR = os.path.join(ROOT_DIR, "pages", "profiles")

sys.path.insert(0, SCRIPT_DIR)
from renderers import get_renderer, list_components


def render_fragment(filepath):
    """Re-render a single fragment from its embedded JSON."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Must have DATA block
    if "<!-- DATA:BEGIN" not in content:
        print(
            f"  SKIP  {os.path.relpath(filepath, ROOT_DIR)} "
            f"(no DATA block -- run extract_data.py first)"
        )
        return True

    # Extract component name
    m = re.search(r'data-component="([^"]+)"', content)
    if not m:
        print(f"  FAIL  {filepath} (no data-component attribute)")
        return False
    component_name = m.group(1)

    # Extract JSON
    m = re.search(r"<!-- DATA:BEGIN\s*\n(.*?)\nDATA:END -->", content, re.DOTALL)
    if not m:
        print(f"  FAIL  {filepath} (malformed DATA block)")
        return False

    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        print(f"  FAIL  {filepath} (invalid JSON: {e})")
        return False

    # Get renderer
    renderer = get_renderer(component_name)
    if not renderer:
        print(f"  FAIL  {filepath} (no renderer for '{component_name}')")
        return False

    # Render
    new_html = renderer.render(data)

    # Replace RENDERED block
    new_rendered = f"<!-- RENDERED:BEGIN -->\n{new_html}\n<!-- RENDERED:END -->"
    new_content, count = re.subn(
        r"<!-- RENDERED:BEGIN -->.*?<!-- RENDERED:END -->",
        new_rendered,
        content,
        flags=re.DOTALL,
    )

    if count == 0:
        print(f"  FAIL  {filepath} (no RENDERED block found)")
        return False

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"  OK    {os.path.relpath(filepath, ROOT_DIR)} ({component_name})")
    return True


def discover_fragments(profile_filter=None):
    """Find all fragment HTML files under profiles/."""
    fragments = []
    for profile_name in sorted(os.listdir(PROFILES_DIR)):
        if profile_filter and profile_name != profile_filter:
            continue
        frag_dir = os.path.join(PROFILES_DIR, profile_name, "fragments")
        if not os.path.isdir(frag_dir):
            continue
        for fname in sorted(os.listdir(frag_dir)):
            if fname.endswith(".html"):
                fragments.append(os.path.join(frag_dir, fname))
    return fragments


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python render_fragment.py <fragment.html>")
        print("  python render_fragment.py --all")
        print("  python render_fragment.py --profile <name>")
        sys.exit(1)

    print(f"=== Fragment Renderer ===")
    print(f"Registered renderers: {', '.join(list_components())}\n")

    if sys.argv[1] == "--all":
        fragments = discover_fragments()
    elif sys.argv[1] == "--profile":
        if len(sys.argv) < 3:
            print("ERROR: --profile requires a profile name")
            sys.exit(1)
        fragments = discover_fragments(profile_filter=sys.argv[2])
    else:
        fragments = [os.path.abspath(sys.argv[1])]

    ok, fail = 0, 0
    for fpath in fragments:
        if render_fragment(fpath):
            ok += 1
        else:
            fail += 1

    print(f"\n=== Done: {ok} succeeded, {fail} failed ===")
    if fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
