#!/usr/bin/env python3
"""
Migration script: embeds a JSON data block into existing fragments.

Reads the fragment HTML, extracts structured data via the component's
extract() function, re-renders from that data, and writes the file back
with DATA:BEGIN / RENDERED:BEGIN markers.

Usage:
    python extract_data.py <fragment.html>              # migrate one file
    python extract_data.py --all                        # migrate all fragments
    python extract_data.py --profile frontend-development  # migrate one profile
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


def migrate_fragment(filepath):
    """Embed JSON data block into an existing fragment file."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Skip if already migrated
    if "<!-- DATA:BEGIN" in content:
        print(f"  SKIP  {os.path.relpath(filepath, ROOT_DIR)} (already has DATA block)")
        return True

    # Parse root div attributes
    m = re.search(
        r'<div\s+class="fragment"\s+data-component="([^"]+)"\s+id="([^"]+)"',
        content,
    )
    if not m:
        print(f"  FAIL  {filepath} (can't parse root div)")
        return False

    component_name = m.group(1)
    fragment_id = m.group(2)

    renderer = get_renderer(component_name)
    if not renderer:
        print(
            f"  FAIL  {os.path.relpath(filepath, ROOT_DIR)} "
            f"(no renderer for '{component_name}')"
        )
        return False

    # Extract inner HTML (everything between root div open and close)
    root_open_end = content.index(">", m.start()) + 1
    root_close_start = content.rindex("</div>")
    inner_html = content[root_open_end:root_close_start]

    # Extract data and re-render
    data = renderer.extract(inner_html)
    rendered_html = renderer.render(data)

    # Build new file
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    new_content = (
        f'<div class="fragment" data-component="{component_name}" id="{fragment_id}">\n'
        f"\n"
        f"<!-- DATA:BEGIN\n"
        f"{json_str}\n"
        f"DATA:END -->\n"
        f"\n"
        f"<!-- RENDERED:BEGIN -->\n"
        f"{rendered_html}\n"
        f"<!-- RENDERED:END -->\n"
        f"\n"
        f"</div>\n"
    )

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
        print("  python extract_data.py <fragment.html>")
        print("  python extract_data.py --all")
        print("  python extract_data.py --profile <name>")
        sys.exit(1)

    print(f"=== Fragment Data Extraction ===")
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

    ok, fail, skip = 0, 0, 0
    for fpath in fragments:
        result = migrate_fragment(fpath)
        if result:
            if "already has DATA block" in open(fpath, encoding="utf-8").read()[:200]:
                skip += 1
            else:
                ok += 1
        else:
            fail += 1

    print(f"\n=== Done: {ok} migrated, {skip} skipped, {fail} failed ===")
    if fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
