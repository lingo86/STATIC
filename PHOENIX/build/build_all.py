#!/usr/bin/env python3
"""
Ingrid Build-All
================
Discovers every manifest.json under pages/ and runs assemble.py for each.
Copies shared CSS to dist/ (and subdirectories) before assembly.

Page types and their dist layout:
    pages/profiles/*   -> dist/<name>.html          (flat, legacy)
    pages/skillsets/*   -> dist/skillsets/<name>.html
    pages/<type>/*      -> dist/<type>/<name>.html   (future types)

Usage:
    python build_all.py                        # build everything
    python build_all.py frontend-development   # build one page (any type)
"""

import json
import os
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
PAGES_DIR = os.path.join(ROOT_DIR, "pages")
DIST_DIR = os.path.join(ROOT_DIR, "dist")
SHARED_DIR = os.path.join(ROOT_DIR, "shared")
ASSEMBLER = os.path.join(SCRIPT_DIR, "assemble.py")


def copy_shared_assets(dest_dir):
    """Copy design-tokens.css and atoms.css into a directory."""
    os.makedirs(dest_dir, exist_ok=True)
    for fname in os.listdir(SHARED_DIR):
        if fname.endswith(".css"):
            src = os.path.join(SHARED_DIR, fname)
            dst = os.path.join(dest_dir, fname)
            shutil.copy2(src, dst)


def discover_pages(filter_name=None):
    """Discover all page manifests under pages/.

    Returns list of (page_type, page_name, manifest_path) tuples.
    page_type is the subdirectory name under pages/ (e.g. 'profiles', 'skillsets').
    """
    pages = []
    if not os.path.isdir(PAGES_DIR):
        return pages
    for page_type in sorted(os.listdir(PAGES_DIR)):
        type_dir = os.path.join(PAGES_DIR, page_type)
        if not os.path.isdir(type_dir):
            continue
        for page_name in sorted(os.listdir(type_dir)):
            if filter_name and page_name != filter_name:
                continue
            manifest = os.path.join(type_dir, page_name, "manifest.json")
            if os.path.isfile(manifest):
                pages.append((page_type, page_name, manifest))
    return pages


def output_path_for(page_type, page_name):
    """Determine the output path for a given page type and name."""
    if page_type == "profiles":
        # Legacy flat layout: dist/<name>.html
        return os.path.join(DIST_DIR, page_name + ".html")
    else:
        # Nested layout: dist/<type>/<name>.html
        return os.path.join(DIST_DIR, page_type, page_name + ".html")


def build_page(page_type, page_name, manifest_path):
    """Assemble one page."""
    out_path = output_path_for(page_type, page_name)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    result = subprocess.run(
        [sys.executable, ASSEMBLER, manifest_path, out_path],
        capture_output=True, text=True
    )

    rel_out = os.path.relpath(out_path, DIST_DIR)
    if result.returncode != 0:
        print(f"  FAIL  {page_type}/{page_name}")
        if result.stderr:
            print(f"        {result.stderr.strip()}")
        if result.stdout:
            print(f"        {result.stdout.strip()}")
        return False

    print(f"  OK    {page_type}/{page_name} -> dist/{rel_out}")
    return True


def main():
    filter_name = sys.argv[1] if len(sys.argv) > 1 else None

    print("=== Ingrid Build-All ===\n")

    # Step 1: copy shared assets to dist root
    print("[1] Copying shared assets...")
    copy_shared_assets(DIST_DIR)
    print(f"  Copied CSS -> dist/")

    # Step 2: discover all pages
    pages = discover_pages(filter_name)
    if not pages:
        target = filter_name or "(all)"
        print(f"\nNo pages found matching: {target}")
        sys.exit(1)

    # Determine which subdirs need shared CSS copies
    subdirs_seen = set()
    for page_type, page_name, _ in pages:
        if page_type != "profiles":
            subdirs_seen.add(page_type)

    for subdir in sorted(subdirs_seen):
        sub_dist = os.path.join(DIST_DIR, subdir)
        copy_shared_assets(sub_dist)
        print(f"  Copied CSS -> dist/{subdir}/")

    # Step 3: build all pages
    print(f"\n[2] Building {len(pages)} page(s)...\n")

    ok = 0
    fail = 0
    for page_type, page_name, manifest_path in pages:
        if build_page(page_type, page_name, manifest_path):
            ok += 1
        else:
            fail += 1

    print(f"\n=== Done: {ok} succeeded, {fail} failed ===")
    if fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
