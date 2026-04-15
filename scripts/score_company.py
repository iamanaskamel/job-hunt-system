#!/usr/bin/env python3
"""
Company scoring function for Anas's job hunt system.
Deterministic. No LLM. Run as: python3 score_company.py <company_id>
"""

import json
import sys
from pathlib import Path

# --- Configuration ---

TIER_A_COUNTRIES = {"NL", "DE", "GB", "FR", "CH", "DK", "SE"}
TIER_B_COUNTRIES = {"BE", "ES", "PT", "IE", "AT", "NO", "FI"}
TIER_C_COUNTRIES = {"IT", "CZ", "PL", "LU", "IS", "EE", "HU", "RO", "GR", "HR"}

LUXURY_CLIENTS = {
    "dior", "louis vuitton", "hermès", "hermes", "chanel", "gucci",
    "balenciaga", "bottega veneta", "prada", "lvmh", "kering",
    "richemont", "cartier", "vacheron constantin", "van cleef",
    "bvlgari", "bulgari", "fendi", "givenchy", "loewe", "celine",
    "saint laurent", "ysl", "valentino", "burberry", "moncler",
    "rimowa", "tiffany", "tag heuer", "omega", "rolex",
    "audemars piguet", "patek philippe", "jaeger-lecoultre",
    "nike", "adidas", "bmw", "audi", "mercedes", "porsche",
    "rolls royce", "bentley", "ferrari", "lamborghini",
}

PREMIUM_CLIENTS = {
    "apple", "google", "spotify", "samsung", "microsoft",
    "coca-cola", "pepsi", "red bull", "netflix", "adobe",
    "fondation cartier", "serpentine", "tate", "moma",
    "centre pompidou", "v&a", "barbican",
}

TARGET_TECH = {
    "touchdesigner", "webgl", "three.js", "unreal", "unreal engine",
    "python", "openframeworks", "processing", "shader", "glsl",
    "projection mapping", "realtime", "real-time", "generative",
    "creative coding", "ar", "vr", "xr", "unity",
}

EXPERIENTIAL_MEDIUMS = {
    "installation", "exhibition", "experiential", "immersive",
    "activation", "retail", "runway", "touring", "popup", "pop-up",
    "projection", "interactive",
}

DATA_DIR = Path(__file__).parent.parent / "data"


def load_companies():
    path = DATA_DIR / "companies.json"
    if not path.exists():
        return []
    with open(path) as f:
        return json.load(f)


def load_dream_studios():
    path = DATA_DIR / "dream_studios.json"
    if not path.exists():
        return []
    with open(path) as f:
        return json.load(f)


def score_company(company, dream_ids):
    """Returns fit_score, reloc_score, quality_score, tier."""

    # --- Fit Score (0-100) ---
    clients = [c.lower() for c in company.get("clients_recent", [])]
    luxury_hits = sum(1 for c in clients if c in LUXURY_CLIENTS)
    premium_hits = sum(1 for c in clients if c in PREMIUM_CLIENTS)

    tech = [t.lower() for t in company.get("tech_stack", [])]
    tech_hits = sum(1 for t in tech if t in TARGET_TECH)

    projects = company.get("recent_projects", [])
    experiential_hits = 0
    for p in projects:
        medium = (p.get("medium") or "").lower()
        if medium in EXPERIENTIAL_MEDIUMS:
            experiential_hits += 1

    country = company.get("country", "")

    fit = (
        min(luxury_hits * 12, 30)           # luxury client match (max 30)
        + min(premium_hits * 5, 10)          # premium but not luxury (max 10)
        + min(tech_hits * 8, 25)             # tech stack match (max 25)
        + min(experiential_hits * 5, 15)     # experiential work (max 15)
        + (10 if country in TIER_A_COUNTRIES  # location fit (max 10)
           else 7 if country in TIER_B_COUNTRIES
           else 4 if country in TIER_C_COUNTRIES
           else 2)
        + min(len(projects) * 2, 10)         # active portfolio (max 10)
    )
    fit = min(fit, 100)

    # --- Relocation Score (0-100) ---
    signals = [s.lower() for s in company.get("relocation_signals", [])]

    reloc = (
        (30 if any("sponsor" in s or "visa" in s for s in signals) else 0)
        + (25 if any("international" in s for s in signals) else 0)
        + (20 if country in TIER_A_COUNTRIES
           else 12 if country in TIER_B_COUNTRIES
           else 5)
        + (15 if (company.get("team_size") or 0) >= 20 else
           8 if (company.get("team_size") or 0) >= 10 else 3)
        + (10 if any("english" in s for s in signals) else 0)
    )
    reloc = min(reloc, 100)

    # --- Quality Score (0-100) ---
    quality = (
        min(luxury_hits * 15, 35)
        + min(premium_hits * 8, 15)
        + min(len(projects) * 4, 20)
        + (15 if (company.get("team_size") or 0) >= 15 else
           8 if (company.get("team_size") or 0) >= 5 else 3)
        + min(len(company.get("press_mentions", [])) * 5, 15)
    )
    quality = min(quality, 100)

    # --- Tier Decision ---
    has_role = bool(company.get("open_roles"))
    has_open_app = company.get("has_open_application", False)
    is_dream = company.get("id") in dream_ids

    if is_dream:
        # Dream studios always at least Tier B
        if fit >= 60 and (has_role or has_open_app):
            tier = "A"
        else:
            tier = "B"
    elif fit >= 70 and reloc >= 50 and (has_role or has_open_app):
        tier = "A"
    elif fit >= 65 and (has_role or has_open_app or quality >= 80):
        tier = "B"
    elif fit >= 55 and quality >= 75:
        tier = "B"
    elif quality >= 85:
        tier = "C"
    else:
        tier = "D"

    return {
        "fit_score": fit,
        "reloc_score": reloc,
        "quality_score": quality,
        "tier": tier,
        "is_dream_studio": is_dream,
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 score_company.py <company_id>")
        print("       python3 score_company.py --all")
        sys.exit(1)

    companies = load_companies()
    dream_studios = load_dream_studios()
    dream_ids = {s.get("id", s.get("name", "").lower().replace(" ", "-"))
                 for s in dream_studios}

    target = sys.argv[1]

    if target == "--all":
        results = {}
        for c in companies:
            if c.get("status") == "enriched":
                results[c["id"]] = score_company(c, dream_ids)
        print(json.dumps(results, indent=2))
    else:
        company = next((c for c in companies if c["id"] == target), None)
        if not company:
            print(f"Error: company '{target}' not found in companies.json")
            sys.exit(1)
        if company.get("status") != "enriched":
            print(f"Warning: company '{target}' has status '{company.get('status')}', "
                  f"expected 'enriched'. Scoring anyway.")
        result = score_company(company, dream_ids)
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
