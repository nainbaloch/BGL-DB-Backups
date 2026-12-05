# Error Handling

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Required errors
Invalid date/order; missing source HSD; old HSD zero; conflicting revision intervals; negative/invalid freight where not allowed; duplicate same-day revision; lost connection; local/db partial success; malformed JSON; denied Outlook/print; unwritable output; missing font/logo; PDF wrong pages or clipped content.

## Response pattern
Component + field + source record/date + human action + safe recovery. Log technical details without secrets; preserve user changes when Save fails; never silently default missing Actual to zero or impact zero to 50.
