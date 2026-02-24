# Ingrid Pipeline Flow (PHOENIX)

## Overview

Ingrid generates static career-intelligence pages by assembling HTML fragments
into a styled page shell. Each page corresponds to a software-engineering
career profile (e.g. "Frontend Development", "Data Engineering").

## Directory Layout

```
PHOENIX/
  build/              Assembler and renderer scripts
    assemble.py         Single-page assembler
    build_all.py        Batch builder (discovers all profiles)
    render_fragment.py  Re-renders fragment HTML from embedded JSON
    extract_data.py     One-time migration (embeds JSON into existing fragments)
    component-registry.json   CSS/JS per component
    renderers/          Modular component renderers
      __init__.py         Auto-discovery registry
      _heading.py         Shared section-heading helper
      prose_block.py      prose-block renderer
      sticky_intro_stack.py   sticky-intro-stack renderer
      annotated_bar_rows.py   annotated-bar-rows renderer
      expandable_bar_list.py  expandable-bar-list renderer
  components/         19 component HTML reference files
  shared/             Global stylesheets (design-tokens.css, atoms.css)
  prompts/            LLM rendering instructions
    FRAGMENT-PROMPT.md    System prompt for fragment generation
    FRAGMENT-SPEC.md      Fragment HTML contract
  docs/               Pipeline documentation
  pages/              Page-type directories
    profiles/           One subdirectory per career profile
      {profile-name}/
        raw/              Plain-text content (authored by human)
          overview.txt
          specializations.txt
          auxiliary.txt
        fragments/        HTML fragments with embedded JSON data
          overview.html
          specializations.html
          auxiliary.html
        manifest.json     Assembly instructions for this profile
  dist/               Final assembled pages (git-ignored)
```

## Pipeline Steps

### Step 1 -- Author Content

Write plain-text content files in `pages/profiles/{name}/raw/`. Each profile has
three content files:

| File                  | Purpose                              |
|-----------------------|--------------------------------------|
| overview.txt          | Narrative introduction to the role   |
| specializations.txt   | Sub-specializations with skill data  |
| auxiliary.txt         | Complementary skillsets and ratings  |

### Step 2 -- Render Fragments

Feed each content file to an LLM along with:
- The component HTML reference from `components/`
- The system prompt from `prompts/FRAGMENT-PROMPT.md`
- The spec from `prompts/FRAGMENT-SPEC.md`

The LLM outputs a spec-compliant HTML fragment. Save it in
`pages/profiles/{name}/fragments/`.

**Fragment rules** (see FRAGMENT-SPEC.md for full details):
- Single root `<div class="fragment" data-component="..." id="...">`
- No `<style>`, `<script>`, or `<link>` tags
- BEM class names only from the component reference
- `reveal` class on animated sections
- Inline styles only for data-driven values (e.g. bar widths)

### Step 2b -- Embed Data (one-time migration)

After the LLM generates fragment HTML, run `extract_data.py` to embed a
structured JSON data block into the fragment:

```bash
python build/extract_data.py --all
```

This parses each fragment's HTML, extracts the content into a JSON data block,
re-renders the HTML from that data, and writes the file back with two marked
sections:

```html
<div class="fragment" data-component="annotated-bar-rows" id="fe-auxiliary">

<!-- DATA:BEGIN
{
  "heading": { "numeral": "III", "label": "Auxiliary Skills", "title": "..." },
  "items": [
    { "name": "Frontend Testing", "percentage": 50.6, "description": "...", "tags": ["Jest"] }
  ]
}
DATA:END -->

<!-- RENDERED:BEGIN -->
<div class="section-heading reveal">...</div>
<div class="anno-bars">...</div>
<!-- RENDERED:END -->

</div>
```

- **DATA block**: editable JSON -- the source of truth for content
- **RENDERED block**: derived HTML -- regenerated mechanically from the JSON

This step only needs to run once per fragment. After migration, all edits go
through the JSON.

### Step 2c -- Edit and Re-render (ongoing workflow)

To change content (fix a typo, adjust a percentage, reorder items, add a skill):

1. Open the fragment file
2. Edit the JSON in the `DATA:BEGIN` block
3. Run the renderer:

```bash
# One fragment
python build/render_fragment.py pages/profiles/frontend-development/fragments/auxiliary.html

# All fragments for one profile
python build/render_fragment.py --profile frontend-development

# All fragments
python build/render_fragment.py --all
```

The renderer reads the JSON, looks up the component renderer, regenerates the
HTML between `RENDERED:BEGIN` and `RENDERED:END`, and writes the file back.
No LLM call needed.

**What you can edit in the JSON:**

| Edit                     | Example                                    |
|--------------------------|--------------------------------------------|
| Fix a typo               | Change `"name": "Fontend"` to `"Frontend"` |
| Change a percentage      | `"percentage": 50.6` to `85` -- bar width and label both update |
| Reorder items            | Move array elements -- rows render in new order |
| Add/remove a skill       | Append to or remove from the `items` array |
| Change a tag             | Edit the `tags` array                      |
| Change a card color      | Edit `overline_style` or tag `style`       |

### Step 3 -- Write Manifest

Each profile needs a `manifest.json` declaring:

```json
{
  "page_id": "fe",
  "title": "FE -- Career Intelligence | Ingrid",
  "breadcrumb": "",
  "footer_stats": "",
  "components_used": ["prose-block", "sticky-intro-stack", "annotated-bar-rows"],
  "fragments": [
    "fragments/overview.html",
    "fragments/specializations.html",
    "fragments/auxiliary.html"
  ]
}
```

- `components_used` drives CSS/JS collection from the registry
- `fragments` are ordered; assembler stitches them top to bottom
- Fragment paths are relative to the manifest file

### Step 4 -- Assemble

Run the assembler to produce the final page:

```bash
# Single profile
python build/assemble.py pages/profiles/frontend-development/manifest.json dist/frontend-development.html

# All profiles at once
python build/build_all.py
```

The assembler:
1. Reads the manifest
2. Looks up CSS/JS for each component in `component-registry.json`
3. Reads each fragment HTML file (the full file -- only the RENDERED block
   matters; the DATA block is an HTML comment and invisible to the browser)
4. Injects everything into the page shell template (includes Google Fonts,
   scroll-reveal observer, header-shrink behavior)
5. Writes the final `.html` to `dist/`

`build_all.py` also copies `shared/*.css` into `dist/` so the pages can
reference them via relative paths.

## Component Registry

19 components are registered. Each maps to a CSS string and optional JS string.
The assembler inlines these into the page `<style>` and `<script>` blocks.

Components currently used across profiles:
- **prose-block** -- narrative text sections (section I overview)
- **sticky-intro-stack** -- sticky-header card grid (section II specializations)
- **annotated-bar-rows** -- static skill bars with descriptions (section III, <=6 items)
- **expandable-bar-list** -- collapsible skill bars (section III, 7+ items)

## Renderer System

The renderer package (`build/renderers/`) provides deterministic HTML generation
from structured JSON data. Each component has its own module:

| Module                       | Component             | JSON fields                         |
|------------------------------|-----------------------|-------------------------------------|
| `prose_block.py`             | prose-block           | heading, body (paragraphs + pullquotes) |
| `sticky_intro_stack.py`      | sticky-intro-stack    | heading, tagline, note, cards       |
| `annotated_bar_rows.py`      | annotated-bar-rows    | heading, items (name, percentage, description, tags) |
| `expandable_bar_list.py`     | expandable-bar-list   | heading, items (name, percentage, description, tags) |

Each module exports:
- `COMPONENT_NAME` -- string matching the `data-component` attribute
- `extract(html) -> dict` -- parse fragment inner HTML into structured data
- `render(data) -> str` -- render data dict back to fragment inner HTML

The `__init__.py` auto-discovers modules in the directory. Adding a new
component renderer = drop a new `.py` file with the three exports above.

## Adding a New Profile

1. Create `pages/profiles/{new-name}/raw/` with overview.txt, specializations.txt, auxiliary.txt
2. Render fragments via LLM (Step 2) into `pages/profiles/{new-name}/fragments/`
3. Run `python build/extract_data.py --profile {new-name}` to embed JSON data blocks
4. Create `pages/profiles/{new-name}/manifest.json`
5. Run `python build/build_all.py {new-name}`

## Adding a New Component Renderer

1. Create `build/renderers/{component_name}.py`
2. Set `COMPONENT_NAME = "component-name"` (matching the `data-component` value)
3. Implement `extract(html) -> dict` and `render(data) -> str`
4. Use `from . import _heading` if the component includes a section heading
5. The registry picks it up automatically -- no other files need to change
