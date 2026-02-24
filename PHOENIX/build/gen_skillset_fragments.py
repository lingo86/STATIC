#!/usr/bin/env python3
"""
One-shot generator: build the 4 HTML fragments for
pages/skillsets/fullstack-development/ from the raw text files.

Run from PHOENIX root:
    python build/gen_skillset_fragments.py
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
    ROOT_DIR, "pages", "skillsets", "fullstack-development"
)
RAW_DIR = os.path.join(SKILLSET_DIR, "raw")
FRAG_DIR = os.path.join(SKILLSET_DIR, "fragments")
os.makedirs(FRAG_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

BAND_TO_BADGE = {
    "VERY HIGH": "very-high",
    "HIGH": "high",
    "MID": "mid",
    "LOW": "low",
    "VERY LOW": "very-low",
}

BAND_TO_PCT = {
    "VERY HIGH": 95,
    "HIGH": 75,
    "MID": 50,
    "LOW": 25,
    "VERY LOW": 10,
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
# 1. Overview  ->  hero-centered
# ---------------------------------------------------------------------------

def gen_overview():
    data = {
        "label": "Skillset Analysis",
        "heading": "Fullstack Development",
        "description": (
            "This taxonomy covers skills and knowledge areas demanded in "
            "frontend development roles across five seniority levels: "
            "Entry, Junior, Mid, Senior, and Staff. Each item carries a "
            "prevalence band indicating how frequently it appears in job "
            "postings at that level."
        ),
    }
    return write_fragment("overview.html", "hero-centered", "skillset-fullstack-overview", data)


# ---------------------------------------------------------------------------
# 2. Skill & Knowledge Data  ->  filtered-taxonomy-browser
# ---------------------------------------------------------------------------

def parse_skill_tables(text):
    """Parse skill data tables from the raw text."""
    levels = {}
    current_level = None

    for line in text.split("\n"):
        line = line.strip()
        # Detect level header
        m = re.match(r"^###\s+(Entry|Junior|Mid|Senior|Staff)\s+Level", line)
        if m:
            current_level = m.group(1).lower()
            levels[current_level] = []
            continue

        # Detect part separator
        if line.startswith("## PART 2"):
            current_level = None
            continue

        # Parse table rows
        if current_level and line.startswith("|") and not line.startswith("|---") and not line.startswith("| Category"):
            parts = [p.strip() for p in line.split("|")]
            parts = [p for p in parts if p]
            if len(parts) >= 4:
                levels[current_level].append({
                    "category": parts[0],
                    "subcategory": parts[1],
                    "band": parts[2],
                    "skills": parts[3],
                })

    return levels


def parse_knowledge_tables(text):
    """Parse knowledge data tables from the raw text."""
    # Find Part 2 section
    part2_start = text.find("## PART 2")
    if part2_start < 0:
        return {}

    text = text[part2_start:]
    levels = {}
    current_level = None

    for line in text.split("\n"):
        line = line.strip()
        m = re.match(r"^###\s+(Entry|Junior|Mid|Senior|Staff)\s+Level", line)
        if m:
            current_level = m.group(1).lower()
            levels[current_level] = []
            continue

        if current_level and line.startswith("|") and not line.startswith("|---") and not line.startswith("| Category"):
            parts = [p.strip() for p in line.split("|")]
            parts = [p for p in parts if p]
            if len(parts) >= 3:
                levels[current_level].append({
                    "category": parts[0],
                    "band": parts[1],
                    "knowledge": parts[2],
                })

    return levels


def build_taxo_data(skill_levels, knowledge_levels):
    """Build TAXO_DATA keyed by 'layer|level'."""
    taxo_data = {}

    # For each level, build skill cards
    for level_key in LEVEL_KEYS:
        # Skills for this level
        skill_rows = skill_levels.get(level_key, [])
        skill_cards = build_skill_cards(skill_rows, level_key)

        # Knowledge for this level
        knowledge_rows = knowledge_levels.get(level_key, [])
        knowledge_cards = build_knowledge_cards(knowledge_rows, level_key)

        taxo_data[f"skills|{level_key}"] = skill_cards
        taxo_data[f"knowledge|{level_key}"] = knowledge_cards
        taxo_data[f"all|{level_key}"] = skill_cards + knowledge_cards

    # "all" level views
    all_skill_cards = []
    all_knowledge_cards = []
    for level_key in LEVEL_KEYS:
        all_skill_cards.extend(taxo_data.get(f"skills|{level_key}", []))
        all_knowledge_cards.extend(taxo_data.get(f"knowledge|{level_key}", []))

    # For "all|all", combine unique categories across all levels
    taxo_data["skills|all"] = build_merged_skill_cards(skill_levels)
    taxo_data["knowledge|all"] = build_merged_knowledge_cards(knowledge_levels)
    taxo_data["all|all"] = taxo_data["skills|all"] + taxo_data["knowledge|all"]

    return taxo_data


def build_skill_cards(rows, level_key):
    """Build taxo cards from skill rows for a single level."""
    categories = {}
    for row in rows:
        cat = row["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(row)

    cards = []
    for i, (cat, items) in enumerate(categories.items()):
        subs = []
        for item in items:
            badge = BAND_TO_BADGE.get(item["band"], "mid")
            pct = BAND_TO_PCT.get(item["band"], 50)
            subs.append({
                "name": item["subcategory"],
                "percentage": pct,
                "badge": badge,
                "tag": item["band"],
            })
        cards.append({
            "accent": ACCENT_GRADIENTS[i % len(ACCENT_GRADIENTS)],
            "overline": f"Skills \u00b7 {level_key.title()}",
            "title": cat,
            "subs": subs,
        })
    return cards


def build_knowledge_cards(rows, level_key):
    """Build taxo cards from knowledge rows for a single level."""
    cards = []
    for i, row in enumerate(rows):
        badge = BAND_TO_BADGE.get(row["band"], "mid")
        pct = BAND_TO_PCT.get(row["band"], 50)
        # Split knowledge areas into individual subs
        areas = [a.strip() for a in row["knowledge"].split(",")]
        subs = [
            {
                "name": area,
                "percentage": pct,
                "badge": badge,
                "tag": row["band"],
            }
            for area in areas
        ]
        cards.append({
            "accent": ACCENT_GRADIENTS[(i + 3) % len(ACCENT_GRADIENTS)],
            "overline": f"Knowledge \u00b7 {level_key.title()}",
            "title": row["category"],
            "subs": subs,
        })
    return cards


def build_merged_skill_cards(skill_levels):
    """Build merged skill cards across all levels (for 'skills|all')."""
    # Collect all unique categories, picking highest band seen
    cat_subs = {}
    for level_key in LEVEL_KEYS:
        for row in skill_levels.get(level_key, []):
            cat = row["category"]
            if cat not in cat_subs:
                cat_subs[cat] = {}
            sub = row["subcategory"]
            existing_band = cat_subs[cat].get(sub, {}).get("band_val", -1)
            band_val = list(BAND_TO_PCT.values())[
                list(BAND_TO_BADGE.keys()).index(row["band"])
            ] if row["band"] in BAND_TO_BADGE else 50
            if band_val > existing_band:
                cat_subs[cat][sub] = {
                    "band": row["band"],
                    "band_val": band_val,
                }

    cards = []
    for i, (cat, subs_dict) in enumerate(cat_subs.items()):
        subs = []
        for sub_name, info in subs_dict.items():
            badge = BAND_TO_BADGE.get(info["band"], "mid")
            pct = BAND_TO_PCT.get(info["band"], 50)
            subs.append({
                "name": sub_name,
                "percentage": pct,
                "badge": badge,
                "tag": info["band"],
            })
        cards.append({
            "accent": ACCENT_GRADIENTS[i % len(ACCENT_GRADIENTS)],
            "overline": "Skills \u00b7 All Levels",
            "title": cat,
            "subs": subs,
        })
    return cards


def build_merged_knowledge_cards(knowledge_levels):
    """Build merged knowledge cards across all levels."""
    cat_band = {}
    cat_areas = {}
    for level_key in LEVEL_KEYS:
        for row in knowledge_levels.get(level_key, []):
            cat = row["category"]
            band_val = BAND_TO_PCT.get(row["band"], 50)
            if cat not in cat_band or band_val > cat_band[cat]["val"]:
                cat_band[cat] = {"band": row["band"], "val": band_val}
            if cat not in cat_areas:
                cat_areas[cat] = set()
            for area in row["knowledge"].split(","):
                cat_areas[cat].add(area.strip())

    cards = []
    for i, (cat, info) in enumerate(cat_band.items()):
        badge = BAND_TO_BADGE.get(info["band"], "mid")
        pct = BAND_TO_PCT.get(info["band"], 50)
        areas = sorted(cat_areas.get(cat, []))
        subs = [
            {"name": a, "percentage": pct, "badge": badge, "tag": info["band"]}
            for a in areas
        ]
        cards.append({
            "accent": ACCENT_GRADIENTS[(i + 3) % len(ACCENT_GRADIENTS)],
            "overline": "Knowledge \u00b7 All Levels",
            "title": cat,
            "subs": subs,
        })
    return cards


def gen_skill_knowledge():
    raw_path = os.path.join(RAW_DIR, "skill_&_knowledge_data.txt")
    with open(raw_path, "r", encoding="utf-8") as f:
        text = f.read()

    skill_levels = parse_skill_tables(text)
    knowledge_levels = parse_knowledge_tables(text)
    taxo_data = build_taxo_data(skill_levels, knowledge_levels)

    data = {
        "heading": {
            "numeral": "II",
            "label": "Taxonomy",
            "title": "Skills & Knowledge by Seniority",
            "desc": "Explore tools, frameworks, and knowledge areas across five seniority levels. Filter by layer and level to focus your view.",
        },
        "filters": [
            {
                "label": "Layer",
                "id": "taxoLayerFilters",
                "attr": "data-layer",
                "options": [
                    {"key": "all", "label": "All"},
                    {"key": "skills", "label": "Skills"},
                    {"key": "knowledge", "label": "Knowledge"},
                ],
            },
            {
                "label": "Seniority",
                "id": "taxoLevelFilters",
                "attr": "data-level",
                "options": [
                    {"key": "all", "label": "All Levels"},
                    {"key": "entry", "label": "Entry"},
                    {"key": "junior", "label": "Junior"},
                    {"key": "mid", "label": "Mid"},
                    {"key": "senior", "label": "Senior"},
                    {"key": "staff", "label": "Staff"},
                ],
            },
        ],
        "data": taxo_data,
    }

    return write_fragment(
        "skill-knowledge-data.html",
        "filtered-taxonomy-browser",
        "skillset-fullstack-taxonomy",
        data,
    )


# ---------------------------------------------------------------------------
# 3. Distribution Data  ->  tabbed-heatmap-matrix
# ---------------------------------------------------------------------------

def gen_distribution():
    """Parse distribution tables and build heatmap data."""

    # Framework distribution — percentages
    framework_rows = [
        {"label": "React", "values": [50.0, 52.7, 44.9, 53.0, 52.9]},
        {"label": "Multi-Framework", "values": [10.0, 25.5, 26.2, 23.7, 11.8]},
        {"label": "Angular", "values": [0, 12.7, 16.0, 16.8, 23.5]},
        {"label": "Framework Agnostic", "values": [30.0, 7.3, 11.3, 5.2, 11.8]},
        {"label": "Vue", "values": [0, 1.8, 1.6, 1.3, 0]},
    ]

    # Auxiliary skill distribution — percentages
    auxiliary_rows = [
        {"label": "Testing", "values": [30.0, 43.6, 48.4, 55.6, 41.2]},
        {"label": "CI/CD & DevOps", "values": [30.0, 23.6, 40.5, 48.7, 35.3]},
        {"label": "Cloud", "values": [10.0, 20.0, 23.4, 32.8, 29.4]},
        {"label": "Node.js Backend", "values": [30.0, 18.2, 18.3, 23.3, 29.4]},
        {"label": "Database", "values": [20.0, 14.5, 19.4, 18.5, 17.6]},
        {"label": "Mobile", "values": [0, 10.9, 7.9, 8.2, 5.9]},
    ]

    columns = ["Entry", "Junior", "Mid", "Senior", "Staff"]

    data = {
        "heading": {
            "numeral": "III",
            "label": "Distribution",
            "title": "Framework & Auxiliary Skill Distribution",
            "desc": "Percentage of job postings requiring each framework or skill cluster, broken down by seniority level.",
        },
        "tabs": [
            {"key": "frameworks", "label": "Core Frameworks"},
            {"key": "auxiliary", "label": "Auxiliary Skills"},
        ],
        "legend": [
            {"color": "#1a6b6b", "label": "Very High (80%+)"},
            {"color": "#4a6741", "label": "High (60\u201379%)"},
            {"color": "#c9a961", "label": "Mid (40\u201359%)"},
            {"color": "#b5654a", "label": "Low (20\u201339%)"},
            {"color": "#d4c4a8", "label": "Very Low (1\u201319%)"},
            {"color": "background:var(--white);border:1px solid var(--sepia)", "label": "Absent (0%)"},
        ],
        "data": {
            "frameworks": {
                "columns": columns,
                "rows": framework_rows,
            },
            "auxiliary": {
                "columns": columns,
                "rows": auxiliary_rows,
            },
        },
    }

    return write_fragment(
        "distribution-data.html",
        "tabbed-heatmap-matrix",
        "skillset-fullstack-distribution",
        data,
    )


# ---------------------------------------------------------------------------
# 4. Observations  ->  keyed-insight-list
# ---------------------------------------------------------------------------

def gen_observations():
    raw_path = os.path.join(RAW_DIR, "observations.txt")
    with open(raw_path, "r", encoding="utf-8") as f:
        text = f.read()

    insights = []
    # Split on bold-lead paragraphs
    paragraphs = re.split(r"\n\n+", text.strip())
    for para in paragraphs:
        para = para.strip()
        if not para or para.startswith("##"):
            continue
        # Extract bold key: **Key phrase**
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", para, re.DOTALL)
        if m:
            key = m.group(1).strip()
            body = m.group(2).strip()
            # Convert markdown bold to HTML
            body = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", body)
            # Convert markdown italic to HTML
            body = re.sub(r"\*(.+?)\*", r"<em>\1</em>", body)
            # Convert dashes
            body = body.replace(" — ", " &mdash; ")
            body = body.replace(" – ", " &ndash; ")
            # Convert straight quotes to curly quotes pairwise
            count = 0
            result = []
            for ch in body:
                if ch == '"':
                    result.append("&ldquo;" if count % 2 == 0 else "&rdquo;")
                    count += 1
                else:
                    result.append(ch)
            body = "".join(result)

            insights.append({"key": key, "text": body})

    data = {
        "heading": {
            "numeral": "IV",
            "label": "Observations",
            "title": "Notable Findings",
            "desc": "Key insights extracted from the taxonomic data analysis.",
        },
        "insights": insights,
    }

    return write_fragment(
        "observations.html",
        "keyed-insight-list",
        "skillset-fullstack-observations",
        data,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=== Generating Fullstack Skillset Fragments ===\n")

    ok = 0
    ok += gen_overview()
    ok += gen_skill_knowledge()
    ok += gen_distribution()
    ok += gen_observations()

    print(f"\n=== Done: {ok}/4 fragments generated ===")


if __name__ == "__main__":
    main()
