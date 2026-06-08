#!/usr/bin/env python3
"""First-pass ALC lead scoring for CSV files.

This script is intentionally conservative. It uses keyword evidence in common CSV
columns to create a starting score and tier. A human or Manus should still review
high-value leads using the full rubrics in references/qualification-rubrics.md.

Usage:
  python scripts/score_leads.py input.csv output.csv
"""

import argparse
import csv
import re
from pathlib import Path

PRIMARY_POSITIVE = {
    "segment_fit": ["freight agent", "independent freight", "logistics sales", "freight broker agent", "freight sales", "freight forwarder", "3pl", "third party logistics", "brokerage sales"],
    "freight_expertise": ["ocean freight", "air freight", "import", "export", "customs", "freight forwarding", "shipment", "carrier", "quote", "logistics", "supply chain"],
    "commodity_focus": ["pharma", "pharmaceutical", "medical device", "electronics", "lithium", "automotive", "auto parts", "capital goods", "industrial equipment", "machinery", "petroleum", "chemical", "hazmat"],
    "pain_or_offer": ["leads", "shipper", "pricing", "rates", "quoting", "margin", "compliance", "tracking", "visibility", "sales growth", "book of business"],
    "geo": ["los angeles", "long beach", "houston", "new york", "new jersey", "savannah", "miami", "chicago", "dallas", "atlanta", "port"],
}

SHIPPER_POSITIVE = ["manufacturer", "distributor", "importer", "exporter", "shipper", "beverage", "food", "metals", "building materials", "industrial", "loads", "lanes", "freight spend", "transportation manager"]
TRADE_POSITIVE = ["bulk wine", "bulk spirits", "distillery", "winery", "closeout", "scrap", "non-ferrous", "copper", "aluminum", "brass", "stainless", "smelter", "foundry", "export trader", "recycling"]
NEGATIVE = ["moving company", "courier", "local delivery", "warehouse only", "domestic trucking", "trucking only", "no experience", "peddler", "one-off", "lowest price", "load board only"]
DECISION_TITLES = ["owner", "founder", "president", "ceo", "vp", "director", "manager", "freight agent", "logistics agent", "sales", "operations", "procurement", "supply chain"]

OUTPUT_FIELDS = [
    "lead_name", "company", "website", "contact_title", "segment", "fit_tier", "score",
    "score_basis", "evidence", "missing_info", "personalization_angle", "recommended_offer",
    "next_best_action", "disqualification_reason", "source"
]

def norm(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()

def row_text(row):
    return " ".join(norm(v).lower() for v in row.values())

def has_any(text, terms):
    return [term for term in terms if term in text]

def infer_name(row):
    for key in ["lead_name", "name", "contact", "person", "full_name"]:
        if key in row and norm(row[key]):
            return norm(row[key])
    return ""

def infer_company(row):
    for key in ["company", "company_name", "account", "organization"]:
        if key in row and norm(row[key]):
            return norm(row[key])
    return ""

def infer_title(row):
    for key in ["title", "contact_title", "job_title", "position", "role"]:
        if key in row and norm(row[key]):
            return norm(row[key])
    return ""

def infer_website(row):
    for key in ["website", "domain", "url", "company_url"]:
        if key in row and norm(row[key]):
            return norm(row[key])
    return ""

def score_row(row):
    text = row_text(row)
    evidence = []
    score = 0
    disq = ""

    neg_hits = has_any(text, NEGATIVE)
    if neg_hits:
        score -= 25
        evidence.append("negative: " + ", ".join(neg_hits[:5]))
        disq = "Possible anti-ICP signal: " + ", ".join(neg_hits[:5])

    category_hits = {}
    primary_hits = []
    for category, terms in PRIMARY_POSITIVE.items():
        hits = has_any(text, terms)
        category_hits[category] = hits
        primary_hits.extend(hits[:3])

    title_text = infer_title(row).lower()
    title_hits = has_any(title_text, DECISION_TITLES)
    segment_hits = category_hits.get("segment_fit", [])
    freight_hits = category_hits.get("freight_expertise", [])
    commodity_hits = category_hits.get("commodity_focus", [])
    pain_hits = category_hits.get("pain_or_offer", [])
    geo_hits = category_hits.get("geo", [])

    primary_eligible = bool(segment_hits) or "freight agent" in title_text or "logistics agent" in title_text or ("sales" in title_text and bool(freight_hits))

    shipper_hits = has_any(text, SHIPPER_POSITIVE)
    trade_hits = has_any(text, TRADE_POSITIVE)

    if primary_eligible:
        segment = "Primary Platform User"
        score += 25 if segment_hits else 10
        score += 20 if freight_hits else 0
        score += 15 if commodity_hits else 0
        score += 15 if pain_hits else 0
        score += 5 if geo_hits else 0
        evidence.append("platform evidence: " + ", ".join(sorted(set(primary_hits))[:8]))
        recommended_offer = "Freight-agent platform access, shipper lead review, and quoting/pricing support"
        personalization = "Connect ALC to freight revenue growth, faster quoting, lead access, and commodity-specific support"
    elif trade_hits:
        segment = "Trade-Line Prospect"
        score += min(60, 10 * len(trade_hits))
        evidence.append("trade-line evidence: " + ", ".join(sorted(set(trade_hits))[:8]))
        recommended_offer = "Buyer/seller matchmaking review with freight support if logistics affects margin"
        personalization = "Connect ALC to deliverable volume, buyer/seller access, and freight-enabled spread protection"
    elif shipper_hits:
        segment = "Shipper Freight Prospect"
        score += min(60, 10 * len(shipper_hits))
        if freight_hits: score += 10
        if pain_hits: score += 10
        evidence.append("shipper evidence: " + ", ".join(sorted(set(shipper_hits))[:8]))
        recommended_offer = "Freight cost, lane, visibility, and compliance review"
        personalization = "Connect ALC to recurring lanes, capacity/rate pain, visibility, and documentation"
    else:
        segment = "Unclear"
        recommended_offer = "Enrich before outreach"
        personalization = "Insufficient evidence; confirm freight role, volume, and pain before messaging"

    if title_hits:
        score += 10
        evidence.append("decision title: " + ", ".join(title_hits[:3]))


    score = max(0, min(100, score))
    if disq and score < 55:
        tier = "Disqualified"
        next_action = "Pass unless user confirms strategic reason"
    elif score >= 80:
        tier = "Tier 1: Pursue Now"
        next_action = "Prioritize personalized outreach and meeting attempt"
    elif score >= 55:
        tier = "Tier 2: Nurture / Trigger-Based"
        next_action = "Enrich missing fields and outreach if trigger exists"
    elif score >= 35:
        tier = "Tier 3: Low Priority"
        next_action = "Deprioritize; enrich only if list quality is low"
    else:
        tier = "Disqualified" if disq else "Tier 3: Low Priority"
        next_action = "Pass or enrich only if required"

    missing = []
    if not infer_title(row): missing.append("contact title")
    if not infer_website(row): missing.append("website")
    if segment == "Primary Platform User" and "leads" not in text and "quote" not in text and "pricing" not in text:
        missing.append("specific platform pain")
    if segment == "Shipper Freight Prospect" and "loads" not in text and "freight spend" not in text:
        missing.append("load volume or freight spend")

    out = {field: "" for field in OUTPUT_FIELDS}
    out.update({
        "lead_name": infer_name(row),
        "company": infer_company(row),
        "website": infer_website(row),
        "contact_title": infer_title(row),
        "segment": segment,
        "fit_tier": tier,
        "score": str(score),
        "score_basis": "Keyword-based first-pass score; review against full ALC rubric before final action.",
        "evidence": "; ".join(evidence),
        "missing_info": ", ".join(missing) if missing else "",
        "personalization_angle": personalization,
        "recommended_offer": recommended_offer,
        "next_best_action": next_action,
        "disqualification_reason": disq,
        "source": norm(row.get("source", "")),
    })
    return out

def main():
    parser = argparse.ArgumentParser(description="Score ALC sales leads from a CSV file.")
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()

    with args.input_csv.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    scored = [score_row(row) for row in rows]
    with args.output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(scored)

    print(f"Scored {len(scored)} leads -> {args.output_csv}")

if __name__ == "__main__":
    main()
