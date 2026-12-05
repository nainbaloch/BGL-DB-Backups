# Testing and QA Matrix

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Gates
Static syntax/linters → unit formula tests → input contract tests → integration tests → Windows build → Windows runtime UI → external Excel/Outlook/PSO/Supabase verification → visual PDF/print checks → regression and acceptance.

## Formula fixtures
HSD 389.27 → 389.80, Old Freight 3703, impact 50%: expected change pct ~0.06807871%, expected delta ~2.5215 and expected freight ~3705.5215. Full-precision calculation is canonical; display figures use policy. Confirm actual source data separately.

## PDF regression from a.pdf
At 100% zoom all table text readable; entire Source section on one page region; Detail section must not break after five rows; no lines on otherwise empty continuation page; both sections can use separate explicitly paged sheets; no default microscaling. Labels `0%` must not hide a non-zero impact of ~0.07%. No improper `Retail` title for unverified total-basis freight.

## QA status
Source inspection performed; new documentation generated. No Windows build, COM/Outlook, live Supabase or actual printer tests performed in this documentation task. Prior standalone renderer unit test claims are not reclassified as production runtime proof.
