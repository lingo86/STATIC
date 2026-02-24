#!/usr/bin/env python3
"""
One-shot generator: build the 4 HTML fragments for
pages/skillsets/ai-llm-applications/ from the 6 raw text files.

Run from PHOENIX root:
    python build/gen_ai_llm_fragments.py
"""

import json
import os
import sys
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SCRIPT_DIR)
sys.path.insert(0, SCRIPT_DIR)

from renderers import get_renderer

SKILLSET_DIR = os.path.join(
    ROOT_DIR, "pages", "skillsets", "ai-llm-applications"
)
FRAG_DIR = os.path.join(SKILLSET_DIR, "fragments")
os.makedirs(FRAG_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Band mapping (AI/LLM vocabulary)
# ---------------------------------------------------------------------------

BAND_TO_BADGE = {
    "ABSOLUTELY ESSENTIAL": "very-high",
    "DOMINANT": "very-high",
    "VERY HIGH": "very-high",
    "STRONG": "high",
    "HIGH": "high",
    "NOTABLE": "high",
    "MODERATE": "mid",
    "LOW": "low",
    "QUITE LOW": "very-low",
    "NEGLIGIBLE": "very-low",
    "MINOR": "low",
}

BAND_TO_PCT = {
    "ABSOLUTELY ESSENTIAL": 95,
    "DOMINANT": 90,
    "VERY HIGH": 85,
    "STRONG": 75,
    "HIGH": 75,
    "NOTABLE": 60,
    "MODERATE": 45,
    "LOW": 25,
    "QUITE LOW": 15,
    "NEGLIGIBLE": 5,
    "MINOR": 25,
}

BAND_ORDER = {
    "ABSOLUTELY ESSENTIAL": 7,
    "DOMINANT": 6,
    "VERY HIGH": 5,
    "STRONG": 4,
    "HIGH": 4,
    "NOTABLE": 3,
    "MODERATE": 2,
    "LOW": 1,
    "QUITE LOW": 0,
    "NEGLIGIBLE": -1,
    "MINOR": 1,
}

ACCENT_GRADIENTS = [
    "linear-gradient(to bottom, #1a6b6b, #4a6741)",
    "linear-gradient(to bottom, #4a6741, #c9a961)",
    "linear-gradient(to bottom, #b5654a, #c9a961)",
    "linear-gradient(to bottom, #8b9a7b, #4a6741)",
    "linear-gradient(to bottom, #1a6b6b, #b5654a)",
    "linear-gradient(to bottom, #c9a961, #1a6b6b)",
    "linear-gradient(to bottom, #4a6741, #8b9a7b)",
    "linear-gradient(to bottom, #b5654a, #1a6b6b)",
]

LEVEL_KEYS = ["entry", "junior", "mid", "senior", "staff"]
LEVEL_LABELS = ["Entry", "Junior", "Mid", "Senior", "Staff"]


def read_raw(filename):
    path = os.path.join(SKILLSET_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_fragment(filename, component_name, frag_id, data):
    """Write a fragment file with DATA and RENDERED blocks."""
    renderer = get_renderer(component_name)
    if not renderer:
        print(f"  FAIL  No renderer for '{component_name}'")
        return False

    rendered_html = renderer.render(data)
    json_str = json.dumps(data, indent=2, ensure_ascii=False)

    content = (
        f'<div class="fragment" data-component="{component_name}" id="{frag_id}">\n'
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

    path = os.path.join(FRAG_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  OK    fragments/{filename} ({component_name})")
    return True


# ---------------------------------------------------------------------------
# Shared text-processing helpers
# ---------------------------------------------------------------------------

def clean_prose(text):
    """Convert raw prose to safe HTML text."""
    text = text.strip()
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = text.replace(" --- ", " &mdash; ")
    text = text.replace(" -- ", " &ndash; ")
    count = 0
    result = []
    for ch in text:
        if ch == '"':
            result.append("&ldquo;" if count % 2 == 0 else "&rdquo;")
            count += 1
        else:
            result.append(ch)
    return "".join(result)


def extract_band(text):
    """Extract [BAND] from a line, return (cleaned_line, band)."""
    m = re.search(r"\[([A-Z\s/]+)\]", text)
    if m:
        band = m.group(1).strip()
        cleaned = text[:m.start()].strip() + text[m.end():].strip()
        return cleaned.strip(), band
    return text.strip(), None


def _clean_tool_item(text):
    """Clean a single tool/item name extracted from prose."""
    # Strip trailing period
    text = text.strip().rstrip(".")
    # Strip text after em-dash (prose continuation)
    text = re.split(r"\s*[\u2014\u2013]\s*|\s+--\s+", text)[0].strip()
    # Strip trailing parenthetical
    text = re.sub(r"\s*\(.*?\)\s*$", "", text).strip()
    # Strip leading prose words that leak in
    text = re.sub(
        r"^(?:and|or|including|especially|also|like|such as)\s+",
        "", text, flags=re.IGNORECASE,
    ).strip()
    # Reject items that look like prose (>5 words, contains common verbs)
    words = text.split()
    if len(words) > 5:
        return ""
    prose_signals = {
        "actually", "deploying", "configuring", "managing", "provision",
        "configure", "understanding", "working", "manage", "deploy",
        "knowing", "building", "writing", "handling", "calling",
        "backend", "specific", "broader", "general", "standard",
    }
    if any(w.lower().rstrip(".") in prose_signals for w in words):
        return ""
    # Strip trailing sentence fragment (e.g. "ARM templates. Azure-specific")
    if ". " in text:
        text = text.split(". ")[0].strip()
    # Strip trailing period
    text = text.rstrip(".")
    return text


def _is_tool_line(line):
    """Heuristic: is this line a comma-separated list of tool/item names?"""
    if "," not in line:
        return False
    # Truncate at em-dash or sentence boundary for checking
    check = re.split(r"\s*[\u2014\u2013]\s*|\s+--\s+|\.\s+[A-Z]", line)[0]
    # Strip parentheticals for word-count checking
    check_stripped = re.sub(r"\s*\([^)]*\)", "", check)
    items = [x.strip().rstrip(".") for x in check_stripped.split(",")]
    items = [x for x in items if x]
    if len(items) < 2:
        return False
    avg_words = sum(len(x.split()) for x in items) / len(items)
    return avg_words <= 4


def _extract_tools_from_lines(lines):
    """Extract tool/technology names from content lines below a header.

    Scans lines for comma-separated short-item lists (tool lines).
    Stops at prose sentences. Returns deduplicated list of tool names.
    """
    tools = []
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        # Skip box art
        if line.startswith("+") and "-" in line[:5]:
            break
        if line.startswith("|"):
            continue

        # If line has a [BAND], it's a sub-header -- extract inline tools
        cleaned, band = extract_band(line)
        if band:
            colon_pos = cleaned.find(":")
            if colon_pos > 0:
                subcat_name = cleaned[:colon_pos].strip()
                after = cleaned[colon_pos + 1:].strip()
                if after:
                    # Truncate at sentence boundary (". " followed by uppercase)
                    after = re.split(r"\.\s+[A-Z]", after)[0].strip()
                    # Truncate at em-dash
                    after = re.split(
                        r"\s*[\u2014\u2013]\s*|\s+--\s+", after
                    )[0].strip()
                    items = [x.strip().rstrip(".") for x in after.split(",")]
                    for item in items:
                        item = _clean_tool_item(item)
                        if item and len(item) > 1:
                            tools.append(item)
                # If subcategory named "General X", extract X as a tool name
                gm = re.match(r"^General\s+(.+)$", subcat_name)
                if gm:
                    tools.append(gm.group(1).strip())
            continue

        # Check if line is a tool list
        if _is_tool_line(line):
            # Truncate at em-dash or sentence boundary before splitting
            check = re.split(
                r"\s*[\u2014\u2013]\s*|\s+--\s+|\.\s+[A-Z]", line
            )[0]
            items = [x.strip().rstrip(".") for x in check.split(",")]
            for item in items:
                # Extract tools from parentheses like "Airflow etc." in
                # "Data Pipeline Orchestration (Airflow etc.)"
                paren_m = re.search(r"\(([^)]+)\)", item)
                if paren_m:
                    paren_content = paren_m.group(1)
                    paren_items = [
                        x.strip().rstrip(".")
                        for x in re.split(r",|etc\.?", paren_content)
                    ]
                    for pi in paren_items:
                        pi = _clean_tool_item(pi)
                        if pi and len(pi) > 1:
                            tools.append(pi)
                item = _clean_tool_item(item)
                if item and len(item) > 1:
                    tools.append(item)
            continue

        # Try truncating at sentence boundary and check if prefix is tool-like
        prefix = re.split(r"\.\s+[A-Z]", line)[0].strip().rstrip(".")
        prefix_words = prefix.split()
        if (
            1 <= len(prefix_words) <= 3
            and prefix_words[0][0].isupper()
            and prefix_words[0].lower()
            not in (
                "the", "a", "an", "this", "these", "you", "if", "it",
                "at", "not", "yes", "no", "but", "for", "and", "or",
                "some", "many", "most", "within", "shows", "broad",
            )
        ):
            clean = _clean_tool_item(prefix)
            if clean and len(clean) > 1:
                tools.append(clean)
            continue

        # Otherwise it's prose -- skip (don't break, more tools may follow
        # after prose in subcategory blocks)

    # Deduplicate preserving order
    seen = set()
    unique = []
    for t in tools:
        key = t.lower()
        if key not in seen:
            seen.add(key)
            unique.append(t)
    return unique


# ---------------------------------------------------------------------------
# 1. Overview  ->  hero-centered  (from file1, trimmed)
# ---------------------------------------------------------------------------

def gen_overview():
    text = read_raw("file1_hero_overview.txt")

    intro_text = ""
    in_intro = False
    for line in text.split("\n"):
        if "WHAT THIS PAGE IS" in line:
            in_intro = True
            continue
        if in_intro and line.startswith("==="):
            break
        if in_intro:
            intro_text += line + "\n"

    intro_text = re.sub(r"\n\n+", " ", intro_text.strip())
    intro_text = re.sub(r"\n", " ", intro_text)
    intro_text = re.sub(r"\s+", " ", intro_text).strip()

    data = {
        "label": "Skillset Analysis",
        "heading": "AI & LLM Applications",
        "description": intro_text,
    }
    return write_fragment(
        "overview.html", "hero-centered",
        "skillset-ai-llm-overview", data
    )


# ---------------------------------------------------------------------------
# 2. Taxonomy  ->  filtered-taxonomy-browser  (from file2 + file3)
#
#    ONE card per specialization / auxiliary (~10 total).
#    Each card's subs = top-level category branches with tool tags.
# ---------------------------------------------------------------------------

def _parse_branches(block_text, stop_at_knowledge=False):
    """Parse a specialization or auxiliary block into category branches.

    If stop_at_knowledge=True, stops parsing at '--- Defining Knowledge ---'.

    Returns list of dicts:
        {"name": str, "band": str, "tools": [str]}
    """
    lines = block_text.split("\n")
    branches = []
    current_cat = None
    current_cat_band = None
    content_lines = []  # accumulates lines under current category

    def flush():
        nonlocal current_cat, current_cat_band, content_lines
        if current_cat:
            tools = _extract_tools_from_lines(content_lines)
            branches.append({
                "name": current_cat,
                "band": current_cat_band,
                "tools": tools,
            })
        current_cat = None
        current_cat_band = None
        content_lines = []

    for line in lines:
        stripped = line.strip()

        # Skip empty / separator lines
        if not stripped or stripped.startswith("==="):
            continue
        if stripped.startswith("---"):
            # Stop at knowledge section if requested
            if stop_at_knowledge and "Defining Knowledge" in stripped:
                flush()
                break
            # Section separator -- flush current category
            flush()
            continue
        if stripped.startswith("+-") or stripped.startswith("|"):
            continue
        if re.match(r"^(Share of profile|Prevalence across)", stripped):
            continue

        # Category-level line: not indented, has [BAND]
        if not line.startswith(" ") and not line.startswith("\t"):
            cleaned, band = extract_band(stripped)
            if band and cleaned and len(cleaned) < 100:
                flush()
                current_cat = cleaned.rstrip(":")
                current_cat_band = band
                continue
            # Non-band col-0 line is intro prose -- skip
            continue

        # Everything indented is content under the current category
        if current_cat:
            content_lines.append(stripped)

    flush()
    return branches


def _parse_knowledge_branches(block_text):
    """Parse the 'Defining Knowledge' section specifically.

    Knowledge sections have simpler structure: category [BAND] then
    items listed directly below, no subcategory nesting.
    """
    # Find the knowledge section
    marker = "--- Defining Knowledge ---"
    idx = block_text.find(marker)
    if idx < 0:
        return []
    knowledge_text = block_text[idx + len(marker):]
    # Parse as branches -- same logic works
    branches = _parse_branches(knowledge_text)
    # Tag knowledge branches for display
    for b in branches:
        b["name"] = b["name"] + " (Knowledge)"
    return branches


def _build_card(name, overline, branches, accent_idx):
    """Build a single taxonomy card from parsed branches."""
    subs = []
    for b in branches:
        badge = BAND_TO_BADGE.get(b["band"], "mid")
        pct = BAND_TO_PCT.get(b["band"], 45)
        tag_str = ", ".join(b["tools"]) if b["tools"] else b["band"]
        subs.append({
            "name": b["name"],
            "percentage": pct,
            "badge": badge,
            "tag": tag_str,
        })
    return {
        "accent": ACCENT_GRADIENTS[accent_idx % len(ACCENT_GRADIENTS)],
        "overline": overline,
        "title": name,
        "subs": subs,
    }


def gen_taxonomy():
    file2 = read_raw("file2_secondary_profiles.txt")
    file3 = read_raw("file3_auxiliary_skillsets.txt")

    # --- Parse specializations from file2 ---
    spec_names = re.findall(r"={3,}\n\d+\.\s+(.+)\n={3,}", file2)
    # Split after each "===\n\d. NAME\n===" header
    spec_blocks = re.split(r"={3,}\n\d+\.\s+.+\n={3,}", file2)[1:]

    spec_cards = []
    spec_card_map = {}
    for i, (raw_name, block) in enumerate(zip(spec_names, spec_blocks)):
        name = raw_name.strip()
        # Parse skill branches (stop before "Defining Knowledge")
        skill_branches = _parse_branches(block, stop_at_knowledge=True)
        # Parse knowledge branches
        knowledge_branches = _parse_knowledge_branches(block)
        all_branches = skill_branches + knowledge_branches

        # Extract share band from block
        share_match = re.search(r"Share of profile:\s*(\w[\w\s]*)", block)
        share = share_match.group(1).strip() if share_match else ""
        overline = f"Specialization \u00b7 {share} share"

        card = _build_card(name, overline, all_branches, i)
        spec_cards.append(card)
        safe_key = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        spec_card_map[safe_key] = [card]

    # --- Parse auxiliaries from file3 ---
    aux_names = re.findall(r"={3,}\n\d+\.\s+(.+)\n={3,}", file3)
    aux_blocks = re.split(r"={3,}\n\d+\.\s+.+\n={3,}", file3)[1:]

    aux_cards = []
    aux_card_map = {}
    for i, (raw_name, block) in enumerate(zip(aux_names, aux_blocks)):
        name = raw_name.strip()
        branches = _parse_branches(block)

        # Extract prevalence
        prev_match = re.search(
            r"Prevalence across profile:\s*(\w[\w\s]*)", block
        )
        prevalence = prev_match.group(1).strip() if prev_match else ""
        overline = f"Auxiliary \u00b7 {prevalence}"

        card = _build_card(name, overline, branches, i + len(spec_names))
        aux_cards.append(card)
        safe_key = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        aux_card_map[safe_key] = [card]

    # --- Build TAXO_DATA keyed by "type|detail" ---
    taxo_data = {}
    taxo_data["all|all"] = spec_cards + aux_cards
    taxo_data["specializations|all"] = spec_cards
    taxo_data["auxiliaries|all"] = aux_cards

    for key, cards in spec_card_map.items():
        taxo_data[f"specializations|{key}"] = cards
    for key, cards in aux_card_map.items():
        taxo_data[f"auxiliaries|{key}"] = cards

    # Build filter options
    detail_options = [{"key": "all", "label": "All"}]
    for raw_name in spec_names:
        name = raw_name.strip()
        safe_key = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        detail_options.append({"key": safe_key, "label": name})
    for raw_name in aux_names:
        name = raw_name.strip()
        safe_key = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        detail_options.append({"key": safe_key, "label": name})

    data = {
        "heading": {
            "numeral": "II",
            "label": "Taxonomy",
            "title": "Specializations & Auxiliary Skillsets",
            "desc": (
                "Deep-dive into the defining skills and knowledge for each "
                "specialization and auxiliary cluster. Filter by type and "
                "specific area to focus your view."
            ),
        },
        "filters": [
            {
                "label": "Type",
                "id": "taxoLayerFilters",
                "attr": "data-layer",
                "options": [
                    {"key": "all", "label": "All"},
                    {"key": "specializations", "label": "Specializations"},
                    {"key": "auxiliaries", "label": "Auxiliaries"},
                ],
            },
            {
                "label": "Focus",
                "id": "taxoLevelFilters",
                "attr": "data-level",
                "options": detail_options,
            },
        ],
        "data": taxo_data,
    }

    return write_fragment(
        "taxonomy-data.html",
        "filtered-taxonomy-browser",
        "skillset-ai-llm-taxonomy",
        data,
    )


# ---------------------------------------------------------------------------
# 3. Seniority Heatmap  ->  tabbed-heatmap-matrix  (from file4 + file5)
#
#    Rows = section-level categories (--- Section Name --- headers).
#    Cell value = highest band found in any subcategory within that section.
# ---------------------------------------------------------------------------

# Normalize section names that vary across seniority levels.
# Maps raw (after parenthetical stripping) -> canonical name.
_SKILL_SECTION_MAP = {
    "Deep Learning & ML": "Deep Learning & ML Frameworks",
    "Data Infrastructure": "Other Ecosystems",
    "Infrastructure & Tooling": "Other Ecosystems",
    "BI & Visualization": "Other Ecosystems",
    "Other": "Other Ecosystems",
    "Version Control": "CI/CD & Version Control",
    "CI/CD": "CI/CD & Version Control",
}

_KNOWLEDGE_SECTION_MAP = {
    "Operations & Process": "Operations & Process",
    "Process & Operations": "Operations & Process",
    "Architecture & Operations": "Architecture & Design",
    "Architecture & System Design": "Architecture & Design",
    "NLP & Data": "NLP & Data Sciences",
    "Data & Analytics": "NLP & Data Sciences",
    "Testing & Quality": "Testing & Quality",
    "Security & Compliance": "Security & Compliance",
    "Niche/Emerging": "Niche & Emerging",
    "Niche/Expanding": "Niche & Emerging",
    "Remaining Categories": "Remaining Categories",
    "Expanded Senior Knowledge": "Remaining Categories",
    "Advanced Knowledge": "Remaining Categories",
    "Operations & Reliability": "Operations & Process",
    "AI Governance": "AI Governance & Ethics",
}


def _parse_seniority_sections(text, section_map=None):
    """Parse file4 or file5 into {level_key: {section_name: highest_band}}.

    Groups data by --- Section Name --- headers and keeps the highest
    band seen in each section per seniority level. Uses section_map
    to normalize variant names into canonical ones.
    """
    levels = {}
    current_level = None
    current_section = None

    for line in text.split("\n"):
        stripped = line.strip()

        # Detect level headers
        m = re.match(
            r"^(ENTRY|JUNIOR|MID|SENIOR|STAFF)\s+LEVEL", stripped
        )
        if m:
            current_level = m.group(1).lower()
            levels[current_level] = {}
            current_section = None
            continue

        if current_level is None:
            continue

        # Detect section headers like "--- Category Name ---"
        m = re.match(r"^---\s+(.+?)\s+---$", stripped)
        if m:
            raw_section = m.group(1).strip()
            # Normalize: strip parenthetical qualifiers like "(now HIGH ...)"
            raw_section = re.sub(r"\s*\(.*?\)\s*$", "", raw_section).strip()
            # Apply normalization map
            if section_map:
                raw_section = section_map.get(raw_section, raw_section)
            current_section = raw_section
            continue

        if not stripped or stripped.startswith("==="):
            continue
        if stripped.startswith("+--") or stripped.startswith("|"):
            continue
        # Skip deeply-indented prose (4+ spaces)
        if line.startswith("    "):
            continue

        # Lines with [BAND] are data
        cleaned, band = extract_band(stripped)
        if band and cleaned and current_section:
            section_data = levels[current_level]
            existing = section_data.get(current_section)
            if (
                existing is None
                or BAND_ORDER.get(band, 0) > BAND_ORDER.get(existing, 0)
            ):
                section_data[current_section] = band

    return levels


def gen_seniority_heatmap():
    file4 = read_raw("file4_seniority_skills.txt")
    file5 = read_raw("file5_seniority_knowledge.txt")

    skill_sections = _parse_seniority_sections(file4, _SKILL_SECTION_MAP)
    knowledge_sections = _parse_seniority_sections(file5, _KNOWLEDGE_SECTION_MAP)

    def build_rows(section_levels):
        """Build heatmap rows from section-level data."""
        # Collect all section names in order of first appearance
        all_sections = []
        seen = set()
        for level_key in LEVEL_KEYS:
            for section in section_levels.get(level_key, {}):
                if section not in seen:
                    seen.add(section)
                    all_sections.append(section)

        rows = []
        for section in all_sections:
            values = []
            for level_key in LEVEL_KEYS:
                band = section_levels.get(level_key, {}).get(section)
                values.append(BAND_TO_PCT.get(band, 0) if band else 0)
            rows.append({"label": section, "values": values})
        return rows

    skill_rows = build_rows(skill_sections)
    knowledge_rows = build_rows(knowledge_sections)

    columns = ["Entry", "Junior", "Mid", "Senior", "Staff"]

    data = {
        "heading": {
            "numeral": "III",
            "label": "Seniority Progression",
            "title": "Skills & Knowledge by Seniority Level",
            "desc": (
                "How tool proficiency and knowledge expectations shift from "
                "Entry to Staff. Colour intensity indicates prevalence band "
                "at each seniority level."
            ),
        },
        "tabs": [
            {"key": "skills", "label": "Skills (Tools & Frameworks)"},
            {"key": "knowledge", "label": "Knowledge (Practices & Patterns)"},
        ],
        "legend": [
            {"color": "#1a6b6b", "label": "Very High (80%+)"},
            {"color": "#4a6741", "label": "High (60\u201379%)"},
            {"color": "#c9a961", "label": "Mid (40\u201359%)"},
            {"color": "#b5654a", "label": "Low (20\u201339%)"},
            {"color": "#d4c4a8", "label": "Very Low (1\u201319%)"},
            {
                "color": "background:var(--white);border:1px solid var(--sepia)",
                "label": "Absent (0%)",
            },
        ],
        "data": {
            "skills": {
                "columns": columns,
                "rows": skill_rows,
            },
            "knowledge": {
                "columns": columns,
                "rows": knowledge_rows,
            },
        },
    }

    return write_fragment(
        "seniority-heatmap.html",
        "tabbed-heatmap-matrix",
        "skillset-ai-llm-seniority",
        data,
    )


# ---------------------------------------------------------------------------
# 4. Observations  ->  keyed-insight-list  (from file6)
# ---------------------------------------------------------------------------

def gen_observations():
    text = read_raw("file6_observations.txt")

    pattern = r"={3,}\n(.+?)\n={3,}\n(.*?)(?=\n={3,}\n|\Z)"
    matches = re.findall(pattern, text, re.DOTALL)

    insights = []
    for title, body in matches:
        title = title.strip()
        body = body.strip()

        if title == "AI & LLM APPLICATIONS \u2014 OBSERVATIONS":
            continue

        body = clean_prose(body)
        body = re.sub(r"\n\n+", "<br><br>", body)
        body = re.sub(r"\n", " ", body)
        body = re.sub(r"\s+", " ", body).strip()

        def smart_title(s):
            words = s.lower().split()
            small = {
                "a", "an", "the", "and", "but", "or", "for", "in",
                "of", "on", "to", "is", "at", "by", "from",
            }
            result = []
            for i, w in enumerate(words):
                if w == "ai":
                    result.append("AI")
                elif w == "llm":
                    result.append("LLM")
                elif w == "ml/dl":
                    result.append("ML/DL")
                elif w == "devops":
                    result.append("DevOps")
                elif w == "ci/cd":
                    result.append("CI/CD")
                elif w == "swe":
                    result.append("SWE")
                elif "/" in w:
                    result.append(
                        "/".join(p.capitalize() for p in w.split("/"))
                    )
                elif i == 0 or w not in small:
                    result.append(w.capitalize())
                else:
                    result.append(w)
            return " ".join(result)

        insights.append({"key": smart_title(title), "text": body})

    data = {
        "heading": {
            "numeral": "IV",
            "label": "Observations",
            "title": "Notable Findings",
            "desc": (
                "Cross-cutting insights from reading across both axes "
                "&mdash; seniority and specialization &mdash; and what "
                "they mean for career planning."
            ),
        },
        "insights": insights,
    }

    return write_fragment(
        "observations.html",
        "keyed-insight-list",
        "skillset-ai-llm-observations",
        data,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=== Generating AI & LLM Applications Skillset Fragments ===\n")

    ok = 0
    ok += gen_overview()
    ok += gen_taxonomy()
    ok += gen_seniority_heatmap()
    ok += gen_observations()

    print(f"\n=== Done: {ok}/4 fragments generated ===")


if __name__ == "__main__":
    main()
