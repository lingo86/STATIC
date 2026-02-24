#!/usr/bin/env python3
"""
Ingrid Page Assembler v1
========================
Reads a page manifest, collects fragment HTML files,
looks up component CSS/JS from registry, assembles final page.

Usage:
    python assemble.py anatomia-professionalis.manifest.json output.html
"""

import json
import sys
import os

# ---------------------------------------------------------------------------
# Paths (relative to this script's directory)
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REGISTRY_PATH = os.path.join(SCRIPT_DIR, "component-registry.json")

# ---------------------------------------------------------------------------
# Page shell template
# ---------------------------------------------------------------------------
PAGE_SHELL = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Crimson+Pro:wght@300;400;600;700&family=IBM+Plex+Mono:wght@300;400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="design-tokens.css">
  <link rel="stylesheet" href="atoms.css">
  <style>
    /* === SHELL STYLES === */
    .site-header {{
      position: sticky; top: 0; z-index: 100;
      display: flex; align-items: center; justify-content: space-between;
      padding: 1.1rem var(--content-padding);
      background: var(--white); border-bottom: 1px solid var(--ink);
      box-shadow: var(--shadow-header);
      transition: padding var(--ease-slow);
    }}
    .site-header.scrolled {{ padding: 0.6rem var(--content-padding); }}
    .site-title {{ font-family: var(--font-prose); font-weight: 700; font-size: 1.5rem; color: var(--ink); }}
    .site-title .dot {{ color: var(--signal); }}
    .breadcrumb {{ font-family: var(--font-system); font-size: 0.7rem; letter-spacing: 1.5px; text-transform: uppercase; color: var(--ink-light); }}
    .page-wrap {{ max-width: var(--max-width); margin: 0 auto; padding: 0 var(--content-padding) var(--space-3xl); }}
    .fragment {{ margin-bottom: var(--space-3xl); }}
    .fragment:last-child {{ margin-bottom: 0; }}
    .site-footer {{ max-width: var(--max-width); margin: 0 auto; padding: 0 var(--content-padding) var(--space-2xl); font-family: var(--font-system); font-size: 0.7rem; color: var(--ink-light); letter-spacing: 0.5px; text-align: center; }}
    .site-footer .deco-line {{ width: 100px; height: 2px; background: linear-gradient(to right, transparent, var(--signal), transparent); margin: 0 auto var(--space-xl); }}
    .reveal {{ opacity: 0; transform: translateY(20px); transition: opacity var(--ease-reveal), transform var(--ease-reveal); }}
    .reveal.visible {{ opacity: 1; transform: translateY(0); }}
    @media (prefers-reduced-motion: reduce) {{
      .reveal {{ opacity: 1; transform: none; transition: none; }}
      * {{ transition-duration: 0s !important; animation-duration: 0s !important; }}
    }}
    @media (max-width: 899px) {{
      .site-header {{ padding: 0.8rem var(--space-xl); }}
      .page-wrap {{ padding: 0 var(--space-xl) var(--space-2xl); }}
    }}
    @media (max-width: 599px) {{
      .site-header {{ padding: 0.6rem var(--space-md); }}
      .site-title {{ font-size: 1.3rem; }}
      .page-wrap {{ padding: 0 var(--space-md) var(--space-xl); }}
    }}

    /* === COMPONENT STYLES (auto-collected) === */
{component_css}
  </style>
</head>
<body>

<header class="site-header" id="siteHeader">
  <span class="site-title">ingrid<span class="dot">.</span>fyi</span>
  <span class="breadcrumb">{breadcrumb}</span>
</header>

<div class="page-wrap">
{fragments_html}
</div>

<footer class="site-footer">
  <div class="deco-line"></div>
  <p>{footer_stats}</p>
  <p style="margin-top:0.5rem">ingrid.fyi</p>
</footer>

<script>
  /* === SHELL JS === */
  /* Scroll reveal */
  (function(){{
    var obs=new IntersectionObserver(function(entries){{
      entries.forEach(function(e){{if(e.isIntersecting){{e.target.classList.add('visible');obs.unobserve(e.target);}}}});
    }},{{threshold:0.1,rootMargin:'0px 0px -32px 0px'}});
    document.querySelectorAll('.reveal').forEach(function(el){{obs.observe(el);}});
  }}());
  /* Header shrink */
  window.addEventListener('scroll',function(){{
    document.getElementById('siteHeader').classList.toggle('scrolled',window.scrollY>50);
  }});

  /* === COMPONENT JS (auto-collected) === */
{component_js}
</script>

</body>
</html>
"""


def main():
    if len(sys.argv) < 3:
        print("Usage: python assemble.py <manifest.json> <output.html>")
        sys.exit(1)

    manifest_path = sys.argv[1]
    output_path = sys.argv[2]

    # Resolve manifest relative to CWD, everything else relative to manifest
    manifest_dir = os.path.dirname(os.path.abspath(manifest_path))

    # 1. Read manifest
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # 2. Read component registry
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        registry = json.load(f)

    # 3. Collect CSS and JS for components used (deduplicated, in order)
    css_blocks = []
    js_blocks = []
    for comp in manifest["components_used"]:
        if comp not in registry:
            print(f"WARNING: component '{comp}' not found in registry, skipping")
            continue
        entry = registry[comp]
        if entry.get("css"):
            css_blocks.append(f"    /* --- {comp} --- */\n    {entry['css']}")
        if entry.get("js"):
            js_blocks.append(f"  /* --- {comp} --- */\n  {entry['js']}")

    # 4. Read fragment HTML files (in manifest order)
    fragment_htmls = []
    for frag_path in manifest["fragments"]:
        full_path = os.path.join(manifest_dir, frag_path)
        if not os.path.exists(full_path):
            print(f"ERROR: fragment not found: {full_path}")
            sys.exit(1)
        with open(full_path, "r", encoding="utf-8") as f:
            fragment_htmls.append(f.read().strip())

    # 5. Assemble
    final_html = PAGE_SHELL.format(
        title=manifest.get("title", "Ingrid Page"),
        breadcrumb=manifest.get("breadcrumb", ""),
        footer_stats=manifest.get("footer_stats", ""),
        component_css="\n\n".join(css_blocks),
        component_js="\n\n".join(js_blocks),
        fragments_html="\n\n".join(fragment_htmls),
    )

    # 6. Write output
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final_html)

    print(f"Assembled: {len(manifest['fragments'])} fragments -> {output_path}")
    print(f"Components: {', '.join(manifest['components_used'])}")


if __name__ == "__main__":
    main()
