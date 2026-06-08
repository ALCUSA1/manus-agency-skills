---
name: alc-sales-icp-qualification
description: Qualify, enrich, score, prioritize, and create outreach for ALC sales prospects using ALC's freight-agent, freight-platform, shipper, and trade-line ICPs. Use for lead lists, CRM exports, prospect research, outbound prioritization, freight-agent recruiting, shipper qualification, trade-line deal qualification, and sales messaging for All Logistics Cargo / ALC.
---

# ALC Sales ICP Qualification

Use this skill when the user asks to find, qualify, enrich, score, prioritize, research, segment, or write outreach for ALC prospects. ALC's highest-priority sales motion is converting independent freight agents, logistics sales professionals, small freight forwarders, and small 3PL teams into active users of ALC's freight-agent platform. Shipper-side freight opportunities and trade-line buyer/seller matchmaking are secondary motions with separate qualification logic.

## Always Load These Resources

1. Read `references/icp.md` for target segments, anti-ICP rules, decision-makers, pain points, and offer positioning.
2. Read `references/qualification-rubrics.md` before scoring or prioritizing any prospect.
3. Read `references/messaging-playbook.md` before drafting email, LinkedIn, call scripts, CRM notes, or proposal angles.
4. Use the templates in `templates/` when the user asks for structured outputs.
5. Use `scripts/score_leads.py` for CSV-based first-pass scoring when the user provides a lead list with company, title, industry, description, notes, website, or location columns.

## Core Decision Logic

First determine which ALC motion applies. If the input is an individual agent, freight salesperson, small freight forwarder, brokerage, 3PL, or logistics sales professional, use the **Primary Platform User workflow**. If the input is a manufacturer, distributor, importer, exporter, or shipper with recurring freight volume, use the **Shipper Freight workflow**. If the input is a buyer or seller for beverage alcohol, scrap metal, bulk inventory, closeouts, non-ferrous metals, or commodity trading, use the **Trade-Line workflow**.

If the segment is unclear, classify it provisionally and state what evidence is missing. Do not force-fit poor prospects. ALC should avoid domestic-only trucking, courier-only, moving, warehouse-only, tiny low-volume shippers, low-value local delivery, no-experience aspiring agents, peddlers with inconsistent volume, slow-pay buyers, and enterprises with entrenched procurement processes unless the user explicitly requests otherwise.

## Primary Platform User Workflow

1. Normalize the input into a table with company, contact, title, website, location, segment, freight focus, commodity focus, evidence, and source.
2. Identify whether the prospect is an independent freight agent, logistics sales professional, small freight forwarder, small 3PL, or logistics sales leader.
3. Look for evidence of freight knowledge, sales motivation, ocean/air/import/export experience, high-value commodity exposure, existing book of business, or desire for shipper opportunities.
4. Score the prospect using the primary platform-user rubric in `references/qualification-rubrics.md`.
5. Classify the prospect as **Tier 1: Pursue Now**, **Tier 2: Nurture / Trigger-Based**, **Tier 3: Low Priority**, or **Disqualified**.
6. Recommend the next best action: outreach, LinkedIn connect, discovery call, onboarding pitch, shipper lead review, or pass.
7. Generate personalized outreach only after identifying a specific reason the person can make money with ALC.

## Shipper Freight Workflow

1. Confirm the company is likely the party paying the freight bill and has recurring freight volume.
2. Look for evidence of 15+ loads per month, $500K–$25M annual freight spend, repeatable lanes, low-to-medium tech maturity, capacity/rate/visibility pain, and a reachable freight-budget owner.
3. Prioritize beverage alcohol, food and beverage, scrap/metals, building materials, industrial goods, general manufacturing, and distribution.
4. Score using the shipper freight rubric in `references/qualification-rubrics.md`.
5. Route qualified prospects to a freight assessment, lane review, quote support offer, or discovery call.
6. Avoid one-off freight, tiny shippers, lowest-price-only spot buyers, and accounts locked into sophisticated managed transportation unless a clear trigger exists.

## Trade-Line Workflow

1. Decide whether the prospect is on the sell side, buy side, or both.
2. For beer, wine, and spirits, prioritize bulk wine/spirit, closeouts, distressed inventory, private-label sourcing, import/export brokerage, and brand-distributor matchmaking.
3. For scrap metal, prioritize non-ferrous brokerage, export brokerage, industrial prime-scrap programs, demolition/decommissioning, and specialty materials only when fraud and grading risk can be managed.
4. Score using the trade-line rubric in `references/qualification-rubrics.md`.
5. Verify that real deliverable volume, decision-maker access on both sides, enough spread, and a low-risk introducer structure exist before recommending pursuit.
6. Flag licensing, title-taking, possession, payment, theft/fraud, grading, assay, slow-pay, or logistics risks clearly.

## Output Standards

For lead qualification, return a table using this default structure: `lead_name`, `company`, `segment`, `fit_tier`, `score`, `score_basis`, `evidence`, `missing_info`, `personalization_angle`, `recommended_offer`, `next_best_action`, and `disqualification_reason` when applicable.

For CSV outputs, use the column order in `templates/lead-scorecard.csv`. For outreach, use `templates/outreach-sequence.md`. For CRM updates, use `templates/crm-note.md`.

Never invent facts. Use phrases such as **evidence not found**, **needs confirmation**, or **assumption based on title/industry** when data is incomplete. Separate firmographic fit from outreach messaging. A strong lead score must be based on evidence, not enthusiasm.

## Quality Rules

Prioritize revenue proximity. The best ALC platform prospects are people who can immediately make money from shipper opportunities, faster quoting, and freight sales support. The best shipper prospects have recurring freight pain and budget authority. The best trade-line prospects have real volume, clear ownership, reachable counterparties, and enough spread to justify ALC's involvement.

Keep messaging direct, financially grounded, and freight-specific. Avoid generic AI, SaaS, or logistics buzzwords. Do not overclaim proof. If case studies, close rates, shipment volume, or conversion metrics are unavailable, say so and use the offer angle instead: **join ALC, access freight opportunities, quote faster, and grow freight revenue without building a back office**.
