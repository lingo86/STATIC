# Ingrid Component System — Manifest

## Architecture

```
Tokens       design-tokens.css        Colors, type, spacing, borders, shadows
Atoms        atoms.css                Tags, badges, stats, dividers, headings
Organisms    01–19 HTML files         Section-level components
```

**Linking:** Every HTML component links `design-tokens.css` then `atoms.css`.
All CSS variables use brand guideline names (`--signal`, `--ink`, `--sepia`, etc.).

---

## Component Registry

### Chrome (not LLM-selected)

| # | File | Name | Purpose |
|---|------|------|---------|
| 01 | `01-site-header.html` | **site-header** | Sticky nav + breadcrumb bar. Always present. |

### Page-Level Organisms

| # | File | Name | Purpose |
|---|------|------|---------|
| 02 | `02-hero-centered.html` | **hero-centered** | Full-width centered intro: label + H1 + description |
| 03 | `03-page-toc.html` | **page-toc** | Boxed Table of Contents. Roman (I, II) + Arabic (1, 2) |

### Content Organisms — Prose

| # | File | Name | Purpose |
|---|------|------|---------|
| 04 | `04-prose-block.html` | **prose-block** | Long-form paragraphs + optional blockquotes |

### Content Organisms — Lists & Rows

| # | File | Name | Purpose |
|---|------|------|---------|
| 05 | `05-sticky-intro-stack.html` | **sticky-intro-stack** | Sticky left prose + scrolling right card stack |
| 06 | `06-numbered-steps.html` | **numbered-steps** | Vertical list with gradient circle numerals |
| 07 | `07-grouped-rows.html` | **grouped-rows** | Groups with bordered item rows (title + pct + tags) |
| 08 | `08-foundation-categories.html` | **foundation-categories** | Stat strip + intro + category blocks with skill grids |

### Content Organisms — Card Grids

| # | File | Name | Purpose |
|---|------|------|---------|
| 09 | `09-bubble-progression-grid.html` | **bubble-progression-grid** | 4-col grid, seniority progression bubbles per card |
| 10 | `10-numbered-section-grid.html` | **numbered-section-grid** | 3-col grid, roman numeral + label + annotated items |
| 11 | `11-ranked-card-grid.html` | **ranked-card-grid** | 3-col ranked cards with progress bar + absences |
| 12 | `12-feature-card-grid.html` | **feature-card-grid** | Auto-fit grid, large stat numbers, featured variant |
| 13 | `13-micro-card-grid.html` | **micro-card-grid** | Dense 6-col grid, minimal cards (name + bar + pct) |

### Content Organisms — Data Visualizations

| # | File | Name | Purpose |
|---|------|------|---------|
| 14 | `14-filtered-bar-chart.html` | **filtered-bar-chart** | Tab filters + horizontal bar rows |
| 15 | `15-annotated-bar-rows.html` | **annotated-bar-rows** | Rows: label &#124; bar &#124; description + optional tags |
| 16 | `16-tabbed-range-table.html` | **tabbed-range-table** | Tabs + table with min-max-median range bars |
| 17 | `17-filtered-taxonomy-browser.html` | **filtered-taxonomy-browser** | 2D filters + category card grid with badges/tags |
| 18 | `18-expandable-bar-list.html` | **expandable-bar-list** | Bars with click-to-expand accordion tag strips |
| 19 | `19-tabbed-heatmap-matrix.html` | **tabbed-heatmap-matrix** | Tabs + category × level color-coded chip matrix |

---

## Numbering Scheme

| Level | Style | Example | Used In |
|-------|-------|---------|---------|
| Section | Roman | I, II, III | ToC, section-heading, numbered-section-grid cards |
| Sub-section | Roman.Arabic | III.1, III.2 | subsection-heading |
| Steps | Arabic | 1, 2, 3 | numbered-steps circles |
| Card numerals | Roman | I, II, III | numbered-section-grid internal |

---

## Merges from Original 20

| Original Files | Merged Into | Rationale |
|----------------|-------------|-----------|
| BarChart2 + BarChart3 | `15-annotated-bar-rows` | Identical structure. Tags are now optional per row. |
| CardSet6 + BarChart5 | `17-filtered-taxonomy-browser` | Same card structure. Browser version subsumes the static grid; filters are the differentiator. |

**Dropped:** None of the original 20's capabilities were lost. The 2 merges reduce the library from 20 to 19 files without losing any layout pattern.

---

## Disambiguation Rules

When content could match multiple components, use these rules:

### 1. grouped-rows vs foundation-categories
- **foundation-categories** when: data includes a stat coverage strip AND variable-column skill grids with category accents
- **grouped-rows** when: simple two-level hierarchy with title + percentage + tags per row

### 2. ranked-card-grid vs feature-card-grid
- **ranked-card-grid** when: cards have progress bars AND a "notable absences" sub-section
- **feature-card-grid** when: cards emphasize a single large stat number, one card can be "featured" (wider), and there's a footnote callout

### 3. filtered-bar-chart vs annotated-bar-rows
- **filtered-bar-chart** when: data has tab filters that switch between different bar datasets
- **annotated-bar-rows** when: each row has a prose description (and optional breakdown tags) alongside the bar

### 4. micro-card-grid vs any other grid
- **micro-card-grid** when: high volume (10+ items), each item is minimal (just name + percentage + thin bar)
- Any other grid when items need titles, descriptions, sub-items, or other rich content

### 5. filtered-taxonomy-browser (with filters) vs static grids
- **filtered-taxonomy-browser** when: data has TWO filter dimensions (e.g. layer × seniority)
- Static card grids (09–13) when: data is not filterable

---

## Every Container Has

Each organism (05–19) supports:
1. **Optional section heading** — Roman numeral + label + title + description (via atoms.css `.section-heading`)
2. **Optional subsection heading** — Arabic number + title + description (via atoms.css `.subsection-heading`)
3. **Scroll reveal** — `.reveal` class with IntersectionObserver JS
4. **Responsive breakpoints** — 899px (tablet) and 599px (mobile)
5. **Reduced motion** — via design-tokens.css global rule

---

## Atom Inventory (atoms.css)

| Atom | Class | Variants |
|------|-------|----------|
| Tag | `.tag` | `--outline`, `--signal`, `--signal-fill`, `--rust-fill`, `--moss-fill`, `--gold-fill`, `--ink-fill`, `--rust`, `--moss`, `--interactive` |
| Badge | `.badge` | `--very-high`, `--high`, `--mid`, `--low`, `--very-low` |
| Stat | `.stat` | `--ink`, `--small`; child `.stat__label` |
| Divider | `.divider` | `--deco`, `--accent` |
| Section Label | `.section-label` | — |
| Section Heading | `.section-heading` | children: `__top-row`, `__numeral`, `__label`, `__title`, `__desc` |
| Subsection Heading | `.subsection-heading` | children: `__top-row`, `__numeral`, `__title`, `__desc` |

---

## Token Inventory (design-tokens.css)

| Category | Variables |
|----------|-----------|
| **Colors** | `--parchment`, `--white`, `--ink`, `--ink-light`, `--sepia`, `--signal`, `--signal-light`, `--signal-glow`, `--moss`, `--sage`, `--rust`, `--gold` |
| **Typography** | `--font-prose`, `--font-system`, `--text-hero` through `--text-micro`, `--text-stat`, `--text-numeral`, `--leading-*` (5 scales) |
| **Spacing** | `--space-2xs` through `--space-4xl` (9 steps), `--max-width`, `--content-padding`, `--narrow-max`, `--mid-max` |
| **Borders** | `--border-thin`, `--border-medium`, `--border-accent`, `--border-rust`, `--radius-none` through `--radius-full` (5 scales) |
| **Shadows** | `--shadow-sm` through `--shadow-glow` (6 values) |
| **Transitions** | `--ease-default`, `--ease-slow`, `--ease-reveal` |
| **Gradients** | `--gradient-bar`, `--gradient-accent`, `--gradient-deco` |
