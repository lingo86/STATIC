# Component Registry — Reference

## What It Is

`component-registry.json` is a single universal file mapping each component name to its CSS and JS blocks. The assembler reads this to inject only the styles and scripts needed for a given page.

## Structure

```json
{
  "component-name": {
    "css": "all component-specific CSS as a single string",
    "js": "all component-specific JS as a single string, or empty string if none"
  }
}
```

## What Goes In Each Entry

**`css`** — Everything from the component's `<style>` tag EXCEPT:
- Design token variables (already in `design-tokens.css`)
- Atom classes like `.tag`, `.badge`, `.section-heading`, `.subsection-heading` (already in `atoms.css`)
- The `.reveal` / `.visible` classes (already in the page shell)
- Preview scaffold styles (`.preview-wrap`, `.preview-note`, etc.)
- Reduced motion rules (already in the page shell)

In short: only the CSS unique to that component.

**`js`** — Everything from the component's `<script>` tag EXCEPT:
- The `IntersectionObserver` scroll-reveal snippet (already in the page shell)
- The header shrink listener (already in the page shell)

In short: only the JS unique to that component (accordion toggles, tab switching, bubble sizing, filter handlers, etc.). If the component has no unique JS, use an empty string `""`.

## Rules

- CSS must be a single string (newlines as `\n`)
- JS must be a single string (newlines as `\n`)
- JS must use `document.querySelectorAll` or class-based selectors, not hardcoded IDs (since fragments generate unique IDs)
- One entry per component, keyed by the component name from `data-component`

---

# Prompt: Add a New Component to the Registry

```
You are updating the Ingrid component registry.

Given the component HTML file below, extract:

1. **CSS**: All styles from the <style> tag that are specific to this component.
   EXCLUDE: design-token variables, atom classes (.tag, .badge, .section-heading,
   .subsection-heading, .reveal, .visible), preview scaffold styles (.preview-wrap,
   .preview-note, .preview-content), and reduced-motion rules.

2. **JS**: All scripts from the <script> tag that are specific to this component.
   EXCLUDE: the IntersectionObserver scroll-reveal snippet and the header
   shrink listener.

Output a single JSON object:
{
  "component-name": {
    "css": "...",
    "js": "..."
  }
}

- CSS and JS as single strings with \n for newlines.
- JS must use class-based selectors, not hardcoded IDs.
- If the component has no unique JS, use "".
- Output ONLY the JSON. No explanation.

## Component HTML File:
{paste component HTML here}
```
