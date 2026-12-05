# Business Rules — Canonical

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Priority of authority
1. Latest explicit user-approved instruction/value; 2. approved Excel/source; 3. approved official HSD; 4. management freight; 5. verified Supabase; 6. current HTML; 7. blueprint; 8. inference.

## Formula
`HSD Difference = Current HSD - Old HSD`  
`HSD Change % = HSD Difference / Old HSD × 100`  
`Expected Freight Change % = HSD Change % × Impact % / 100`  
`Expected INC/DEC = Old Freight × Expected Freight Change % / 100`  
`Expected New Freight = Old Freight + Expected INC/DEC`  
`Actual vs Expected Difference = Actual Freight - Expected New Freight`.

Default Impact = 50%, but 0% is valid. Full precision during calculations, display rounding only. Missing Actual => no variance. Old HSD must be nonzero. Separate Local/Retail/Total/Announcement/Expected/Actual. Unknown basis => BASIS PENDING.

## Transactions
Calculator Save validates all fields and persists each dependent view; a partial write must not be acknowledged as full success. No invented HSD basis, effective dates, rates, source rate split or market/retail component.
