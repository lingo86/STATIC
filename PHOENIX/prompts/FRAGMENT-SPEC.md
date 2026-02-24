# Fragment Spec v1

## What is a fragment?

A fragment is a single rendered component section — pure HTML, no `<style>`, no `<script>`.
The assembler stitches fragments into a page shell that provides all CSS and JS.

## Contract

1. **Root wrapper:** Every fragment is a single `<div>` with:
   - `class="fragment"` 
   - `data-component="{component-name}"` (e.g. `hero-centered`, `expandable-bar-list`)
   - `id="{unique-fragment-id}"` (e.g. `frag-hero-1`, `frag-expand-skills`)

2. **No `<style>` or `<script>` tags.** Ever.

3. **No `<html>`, `<head>`, `<body>` tags.** Just the inner HTML.

4. **Class names** must use the component library's existing BEM classes. No invented classes.

5. **IDs inside the fragment** must be globally unique across all fragments in a page.
   Convention: prefix with the fragment id. E.g. `id="frag-expand-skills__list"`

6. **`reveal` class** may be applied to inner elements. The shell provides the observer.

7. **Inline styles** (`style="width:84%"`) are allowed for data-driven values only (bar widths, bubble sizes).

## File naming

`{page-slug}--{fragment-id}.html`

Example: `anatomia-professionalis--frag-hero-1.html`
