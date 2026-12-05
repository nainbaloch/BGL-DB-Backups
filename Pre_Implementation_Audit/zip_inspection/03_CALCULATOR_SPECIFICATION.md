# Calculator Functional and Print Specification

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Required inputs
Old HSD Date; Old HSD (auto only when source verified); Current HSD Date; Current HSD; Freight Effective From; Old Freight **with stated basis**; Impact % (default 50, allow zero); Actual Freight **optional/unknown must remain blank**.

## Calculation (no intermediate rounding)
1. `hsd_diff = current_hsd - old_hsd`
2. `hsd_change_pct = hsd_diff / old_hsd * 100` (reject zero old HSD)
3. `expected_change_pct = hsd_change_pct * impact_pct / 100`
4. `expected_delta = old_freight * expected_change_pct / 100`
5. `expected_new = old_freight + expected_delta`
6. `actual_variance = actual_freight - expected_new` **only when actual exists**.

## Visible controls
Calculate, Save this entry, Print, Reset / Sync Latest. Display KPI cards (HSD Difference, HSD Change %, Impact %, Expected Freight), Source Result Table and Detailed Result Table. Preserve dates, positive/negative signs, consistent per-ton and per-liter units.

## Save transaction
Validate → Calculate → freight record → confirmed HSD basis or BASIS PENDING → Freight History → Date-wise Audit → local state → verified database persistence → refresh → save status. No success message if mandatory cloud write fails. Same-date edit must not silently create duplicate. No guessed Market/Retail split.

## Print visual contract
Source result and detailed result must be **readable at actual page size**. Do not scale full-width tables to microscopic font. Avoid orphaning three detailed rows onto a second page. Set explicit page-size/orientation, minimum legible type size, repeat table headings, deliberate page breaks, and visual checks against HTML source plus attached `a.pdf` failure case. If source and detail cannot fit on one page legibly, use *deliberate* two-page layout (one complete section per page).

## Current sample failure (a.pdf, 21 Oct 2026)
- Page 1 renders both result tables at unreadably tiny scale; detailed result spills to page 2.
- Source result prints `Impact Transferred (50%) = 0%` and `Freight Increase (0%) = 3`, while detailed result shows `Impact % = +0.07%`, `Expected Freight INC/DEC = 2.52` and `Expected New Freight = 3,705.52`.
- Source result `New Retail Freight = 3,706` uses intermediate display rounding while detail shows 3,705.52; distinguish *display rounding* from authoritative full-precision expected value and **do not call Total/Old Freight Retail without approved basis**.
- Page 2 contains only Expected New Freight, Actual Freight, Difference. Actual is missing (`-`), so Difference appropriately remains unknown.
- The old HSD 389.27, new 389.80, delta 0.53, old freight 3703 and 50% impact are sample printed values, **not historical source approvals**.

## Acceptance tests
0% impact, HSD decrease/increase, missing Actual, invalid old HSD, mismatched dates, edits/same date, offline cloud failure; screenshot comparison HTML vs EXE; printable PDF with no clipped or micro-sized rows.
