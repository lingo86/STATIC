# Project Astrid — Brand, Design & Page Generation Guidelines

## Brand Essence

**Concept:** Scholarly naturalism meets career intelligence. We're the Linnaean taxonomy of the job market—rigorous classification that brings order to chaos.

**Tone:** Authoritative but warm. Academic but accessible. Data-rich but not sterile.

**Audience:** Fresh graduates navigating their first career decisions. They need guidance that feels trustworthy, not salesy.

---

## Color Palette

| Name | Variable | Hex / Value | Usage |
|------|----------|-------------|-------|
| Parchment | `--parchment` | `#f8f6f0` | Page background |
| Ink | `--ink` | `#2a2419` | Primary text, headings |
| Ink Light | `--ink-light` | `#5a524a` | Secondary text, descriptions |
| Sepia | `--sepia` | `#d4c4a8` | Borders, dividers, decorative lines |
| Signal (Teal) | `--signal` | `#1a6b6b` | Primary accent, CTAs, interactive elements |
| Signal Light | `--signal-light` | `rgba(26, 107, 107, 0.08)` | Hover backgrounds, subtle highlights |
| Signal Glow | `--signal-glow` | `rgba(26, 107, 107, 0.25)` | Focus states, shadows |
| Moss | `--moss` | `#4a6741` | Secondary accent, category: Foundation |
| Sage | `--sage` | `#8a9a7e` | Tertiary accent, category: Analytics |
| Rust | `--rust` | `#b5654a` | Warm accent, category: Visualization |
| Gold | `--gold` | `#c9a961` | Sparse highlight accent |
| White | `--white` | `#fff` | Cards and elevated surfaces only |

**Rules:**
- Parchment is always the page-level background. White (`#fff`) is allowed for cards and elevated surfaces only.
- Signal teal is the action color—CTAs, active states, progress indicators.
- Use rust, moss, sage for category differentiation, not for actions.
- Avoid saturated or neon colors. Everything should feel "aged paper under warm light."
- Use ONLY the CSS variables for colors — never hardcode hex or rgba values in page-specific CSS.

---

## Typography

| Role | Font | Weight | Size (Desktop) | Notes |
|------|------|--------|----------------|-------|
| Site Title | Crimson Pro | 700 | 2.25rem | Letter-spacing: -0.5px |
| Page Heading (H1) | Crimson Pro | 700 | clamp(1.75rem, 5vw + 0.5rem, 3.5rem) | Line-height: 1.15 |
| Section Heading (H2) | Crimson Pro | 700 | clamp(1.5rem, 4vw, 2.5rem) | — |
| Card Title (H3) | Crimson Pro | 700 | 1.4–1.8rem | — |
| Body Text | Crimson Pro | 300–400 | 1rem–1.05rem | Line-height: 1.8 |
| Labels / Tags | IBM Plex Mono | 300–500 | 0.65–0.8rem | Uppercase, letter-spacing: 2–3px |
| Skill Tags | IBM Plex Mono | 400 | 0.75–0.8rem | Sentence case |
| Numbers (large) | Crimson Pro | 700 | 2.5–3rem | For methodology steps, stats |

**Rules:**
- Crimson Pro for all prose and headings. It's the voice.
- IBM Plex Mono for metadata, labels, tags, breadcrumbs—anything "systematic."
- Never use sans-serif. The serif + monospace pairing is the brand signature.
- Prefer font-weight 300 (light) for body, 700 (bold) for emphasis. Avoid medium weights.

---

## Component Library

### 1. Cards (Taxonomy Cards, Method Cards, Connection Cards)

```
Background: var(--white)
Border: 1px solid var(--sepia)
Padding: 1.5–2.5rem
Hover: box-shadow 0 12px 30px rgba(42, 36, 25, 0.1), border-color → var(--signal)
Top accent bar: 4px gradient (signal → moss), transform scaleX on hover
```

Cards animate in on scroll (fade up, 20px translate). Stagger timing for multiple cards.

### 2. Skill Tags

```
Background: var(--signal-light)
Border: 1px solid rgba(26, 107, 107, 0.2)
Color: var(--signal)
Padding: 0.5rem 0.9rem
Font: IBM Plex Mono, 0.75rem
Hover: background → var(--signal), color → var(--white), translateY(-2px)
Active: scale(0.97)
```

Always interactive (clickable). Minimum touch target: 40px height.

### 3. Hierarchy Nodes

```
Background: var(--white)
Border: 2px solid var(--sepia)
Padding: 1rem–1.5rem
Text-align: center
Bottom bar: 3px var(--signal), width = prevalence percentage (CSS variable)
Hover: border-color → var(--signal), subtle scale (1.03), box-shadow with var(--signal-glow)
```

### 4. Section Labels

```
Font: IBM Plex Mono
Size: 0.65–0.75rem
Transform: uppercase
Letter-spacing: 2–3px
Color: var(--signal)
Weight: 600
```

Always above section headings. The "taxonomic classifier."

### 5. Decorative Line

```
Width: 80–120px
Height: 2px
Background: linear-gradient(to right, transparent, var(--signal), transparent)
Margin: 2–3rem auto
```

Use sparingly—after intro sections, before footers.

### 6. Tree Branches (Skill Trees)

```
Left border: 2px solid var(--sepia)
Padding-left: 1.5–2rem
Bullet: 8px circle, var(--signal), positioned at -5px left
Branch name: Crimson Pro 600, var(--moss) color
```

---

## Layout Principles

- **Max content width:** 1400px, centered
- **Container padding:** 2–4rem horizontal, scales with breakpoints
- **Section spacing:** 3–6rem vertical margins between major sections
- **Card grids:** `grid-template-columns: repeat(auto-fit, minmax(320px, 1fr))`, gap 1.5–2.5rem

**Breakpoints:**
- Mobile: < 600px (single column, reduced padding)
- Tablet: 600–899px (2-column grids, medium padding)
- Desktop: 900px+ (full layouts, generous spacing)

---

## Animation & Interaction

- **Scroll reveal:** Elements fade in + translateY(20px) on intersection. Stagger 100ms between siblings.
- **Hover transitions:** 0.2–0.3s ease for color, transform, box-shadow.
- **Active states:** scale(0.97) for tactile feedback.
- **Header shrink:** Reduce padding on scroll, add subtle box-shadow.

**Rules:**
- Animations should feel organic, not snappy. Ease curves, not linear.
- Never animate layout properties (width, height) on hover—use transform only.
- Ensure all animations respect `prefers-reduced-motion`.

---

## Iconography

- Use simple, line-based icons or single characters in circles.
- Category icons: Roman numerals (I, II, III...) in colored gradient circles.
- Icon containers: 48–60px circles, gradient backgrounds (category-specific colors).

Avoid: emoji, complex illustrations, stock icon sets that break the aesthetic.

---

## Imagery

Minimal. The data *is* the content.

If images are needed:
- Muted, desaturated tones matching the palette
- Texture overlays (paper grain) acceptable
- No stock photography of people
- Data visualizations should use the color palette

---

## Voice & Copy

- **Headings:** Declarative, confident. "Skill Hierarchy by Prevalence" not "Here's a skill hierarchy."
- **Descriptions:** Scholarly but accessible. "Like Linnaeus organized the natural world, we've classified..."
- **Labels:** Precise, taxonomic. "Phylum: Core Competencies"
- **Stats:** Specific. "92% co-occurrence" not "very common."

Avoid: exclamation marks, "awesome," "amazing," marketing superlatives.

---

## Do / Don't

| Do | Don't |
|----|-------|
| Use parchment backgrounds | Use pure white or dark mode for page backgrounds |
| Pair Crimson Pro + IBM Plex Mono | Introduce sans-serif fonts |
| Use signal teal for actions | Use teal for decoration |
| Animate on scroll, subtly | Use flashy or bouncy animations |
| Let data speak | Add decorative illustrations |
| Use roman numerals for categories | Use generic numbered lists |
| Keep generous whitespace | Cram content densely |
| Write with scholarly confidence | Use casual/salesy tone |
| Use CSS variables for all colors | Hardcode hex/rgba values in page CSS |
| Use white for cards/elevated surfaces | Use white as page background |
| Use plain text and spans | Include any `<a>` tags or hyperlinks |

---

## Page Generation Contract

All pages are generated as **single, self-contained HTML files**. Each file must work in two modes: standalone browser preview, and after processing by the strip script for deployment in Wagtail.

### File Structure

```
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{PAGE_TITLE} — Career Intelligence | Ingrid</title>
  <link href="https://fonts.googleapis.com/css2?family=Crimson+Pro:wght@300;400;600;700&family=IBM+Plex+Mono:wght@300;400;500;600&display=swap" rel="stylesheet">
  <style>
    /* BASE STYLES — must appear first, exactly as shown */
    /* HEADER STYLES — for standalone preview */
    /* PAGE-SPECIFIC STYLES — your content styles */
    /* FOOTER STYLES — for standalone preview */
    /* RESPONSIVE — breakpoints at 599px and 899px */
    /* REDUCED MOTION — prefers-reduced-motion */
  </style>
</head>
<body>
  <header>...</header>
  <!-- page content -->
  <footer>...</footer>
  <script>
    /* DATA */
    /* RENDERERS */
    /* EVENT HANDLERS */
    /* SCROLL REVEAL */
    /* HEADER SHRINK — for standalone preview */
    /* INITIAL RENDER */
  </script>
</body>
</html>
```

### Required Base Styles (must appear first in `<style>`, exactly as written)

```css
:root {
  --parchment: #f8f6f0;
  --ink: #2a2419;
  --ink-light: #5a524a;
  --sepia: #d4c4a8;
  --signal: #1a6b6b;
  --signal-light: rgba(26, 107, 107, 0.08);
  --signal-glow: rgba(26, 107, 107, 0.25);
  --moss: #4a6741;
  --sage: #8a9a7e;
  --rust: #b5654a;
  --gold: #c9a961;
  --white: #fff;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

html { scroll-behavior: smooth; }

body {
  font-family: 'Crimson Pro', serif;
  background: var(--parchment);
  color: var(--ink);
  font-weight: 300;
  line-height: 1.8;
  font-size: 1.05rem;
}
```

These are stripped during deployment and moved to the shared base template. They must remain verbatim so the strip script can reliably remove them.

### Required Header (immediately after `<body>`)

```html
<header class="site-header" id="siteHeader">
  <span class="site-title">ingrid<span class="dot">.</span>fyi</span>
  <span class="breadcrumb">
    {PARENT_SECTION} / {PAGE_TITLE}
  </span>
</header>
```

Replace `{PARENT_SECTION}` (e.g., "Profiles", "Cities", "Industries") and `{PAGE_TITLE}` (e.g., "Frontend Development", "Bangalore").

Include the corresponding CSS for `.site-header`, `.site-header.scrolled`, `.site-title`, `.site-title .dot`, `.breadcrumb` under a `/* --- HEADER --- */` comment block. This CSS is stripped during deployment and replaced by nav.js.

### Required Footer (after all page content, before `<script>`)

```html
<footer class="site-footer">
  <div class="deco-line" style="margin-bottom:2rem"></div>
  <p>Data derived from {N} postings · Last updated {DATE}</p>
  <p style="margin-top:0.5rem">ingrid.fyi — Career intelligence through rigorous classification</p>
</footer>
```

Include the corresponding CSS under a `/* --- FOOTER --- */` comment block. This CSS is stripped during deployment.

### Required Header Shrink JS (inside `<script>`)

```javascript
window.addEventListener('scroll', () => {
  document.getElementById('siteHeader').classList.toggle('scrolled', window.scrollY > 50);
});
```

This is stripped during deployment and replaced by nav.js scroll handling.

### CSS Rules

- **Do NOT include any `<a>` tags or hyperlinks anywhere in the page content.** No links in the body, no links in navigation, no CTAs with hrefs. All text is plain text or `<span>` elements.
- All page-specific styles go BETWEEN the header CSS block and the footer CSS block.
- Use CSS comment blocks `/* --- SECTION NAME --- */` to organize styles.
- Use ONLY CSS variables from `:root` for colors. Never hardcode hex or rgba values.
- Class names must be specific and descriptive. Do NOT use bare generic names: `header`, `footer`, `nav`, `main`, `container`, `wrapper`, `content`, `sidebar`. These will collide with the base template or nav.js.
- Acceptable: `.hero`, `.section`, `.card`, `.skill-tag`, `.salary-table`, `.company-card`, etc.

### JS Rules

- All data should be hardcoded as JavaScript objects/arrays at the top of the `<script>` block.
- All DOM queries must use specific IDs or class names. Never use bare element selectors like `document.querySelector('header')` or `document.querySelector('nav')`.
- Use IntersectionObserver for scroll-reveal with class `reveal` / `visible`.
- All event listeners should be scoped to specific elements by ID.

### Responsive Design

Include responsive styles with these breakpoints:
```css
@media (max-width: 899px) { /* tablet */ }
@media (max-width: 599px) { /* mobile */ }
```

Always include reduced motion support:
```css
@media (prefers-reduced-motion: reduce) {
  .reveal { opacity: 1; transform: none; transition: none; }
  * { transition-duration: 0s !important; animation-duration: 0s !important; }
}
```

---

## What the Strip Script Does

For reference — the deployment strip script (`strip_html.py`) processes each generated file by:

1. **Removing:** `<!DOCTYPE>`, `<html>`, `<head>`, `<body>` tags and Google Fonts `<link>`
2. **Removing:** The `<header>...</header>` HTML block
3. **Removing:** The `<footer>...</footer>` HTML block
4. **Removing from `<style>`:** `:root {}`, `* {}`, `html {}`, `body {}`, all `.site-header` / `.site-title` / `.breadcrumb` / `.site-footer` CSS
5. **Removing from `<script>`:** The `siteHeader` scroll listener
6. **Keeping:** All page-specific `<style>` content, all HTML sections, all page-specific `<script>` logic

The output is a content blob (`<style>` + HTML + `<script>`) that gets stored in Wagtail and rendered inside a shared base template that provides the outer HTML shell, Google Fonts, base CSS, and a nav bar via nav.js.

---

## Reference

All new pages should feel like they belong in the same "book"—different chapters, same binding.