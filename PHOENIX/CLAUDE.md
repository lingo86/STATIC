# CLAUDE.md -- Ingrid (PHOENIX)

## Project

Ingrid is a static-site generator for career-intelligence profile pages.
It assembles HTML fragments into styled pages using a Python-based pipeline.

## Key Paths

- `build/assemble.py` -- single-page assembler (reads manifest, outputs HTML)
- `build/build_all.py` -- batch builder (discovers pages/profiles/*/manifest.json)
- `build/render_fragment.py` -- re-renders fragment HTML from embedded JSON data
- `build/extract_data.py` -- one-time migration: embeds JSON data block into existing fragments
- `build/component-registry.json` -- CSS/JS strings keyed by component name
- `build/renderers/` -- modular component renderers (one .py file per component)
- `pages/profiles/{name}/manifest.json` -- per-profile assembly instructions
- `pages/profiles/{name}/raw/*.txt` -- human-authored plain-text content
- `pages/profiles/{name}/fragments/*.html` -- HTML fragments with embedded JSON data
- `components/*.html` -- component HTML reference files (19 total)
- `shared/design-tokens.css` -- design tokens (colors, spacing, typography)
- `shared/atoms.css` -- atomic utility classes
- `prompts/FRAGMENT-PROMPT.md` -- LLM system prompt for rendering fragments
- `prompts/FRAGMENT-SPEC.md` -- fragment HTML contract/spec
- `dist/` -- assembled output pages (do not edit directly)

## Commands

```bash
# Build all 15 profiles
python build/build_all.py

# Build a single profile
python build/build_all.py frontend-development

# Build one page directly
python build/assemble.py pages/profiles/frontend-development/manifest.json dist/frontend-development.html

# Re-render a fragment after editing its JSON data
python build/render_fragment.py pages/profiles/frontend-development/fragments/auxiliary.html

# Re-render all fragments
python build/render_fragment.py --all

# Re-render all fragments for one profile
python build/render_fragment.py --profile frontend-development

# Migrate existing fragments (embed JSON data block) -- one-time
python build/extract_data.py --all
```

## Architecture

Each page is composed of 3 ordered fragments:
1. **overview** (component: prose-block) -- narrative introduction
2. **specializations** (component: sticky-intro-stack) -- sub-specialization cards
3. **auxiliary** (component: annotated-bar-rows or expandable-bar-list) -- complementary skills

Fragment paths in manifests are relative to the manifest file itself.

## Fragment Structure

Each fragment file contains two sections:
1. **DATA block** (`<!-- DATA:BEGIN ... DATA:END -->`) -- editable JSON, the source of truth
2. **RENDERED block** (`<!-- RENDERED:BEGIN ... RENDERED:END -->`) -- derived HTML, never hand-edit

To make content changes: edit the JSON in the DATA block, then run `render_fragment.py`.
The assembler reads the full fragment file (both blocks) -- only the RENDERED HTML matters at assembly time.

## Fragment Rules

- Single root `<div class="fragment" data-component="..." id="...">`
- No `<style>`, `<script>`, or `<link>` tags
- BEM class names only from the component reference file
- `reveal` class for scroll-animated sections
- Inline styles only for data-driven values (bar widths, percentages)
- Prefix all IDs with the page_id from the manifest

## Renderer System

Modular renderer package at `build/renderers/`. Each component has its own module:

| Module                       | Component             |
|------------------------------|-----------------------|
| `prose_block.py`             | prose-block           |
| `sticky_intro_stack.py`      | sticky-intro-stack    |
| `annotated_bar_rows.py`      | annotated-bar-rows    |
| `expandable_bar_list.py`     | expandable-bar-list   |

Each module exports: `COMPONENT_NAME`, `extract(html) -> dict`, `render(data) -> str`.
The `__init__.py` auto-discovers modules -- adding a new component = drop a new .py file.

Shared helpers:
- `_heading.py` -- section-heading extract/render (used by all 4 components)

## Conventions

- Profile directory names use kebab-case matching the output filename
- Fragment files are always named overview.html, specializations.html, auxiliary.html
- Content files are always named overview.txt, specializations.txt, auxiliary.txt
- The dist/ directory is ephemeral -- always regenerate rather than hand-edit
- The RENDERED block in fragments is derived -- edit JSON, run render_fragment.py
- Windows compatibility: avoid Unicode in print statements (use ASCII arrows)
- File encoding: always use UTF-8 for reading/writing HTML and JSON
