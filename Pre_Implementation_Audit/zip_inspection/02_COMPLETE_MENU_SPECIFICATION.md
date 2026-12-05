# Menu Specification

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Existing desktop navigation (observed in provided source / screenshot)
| Menu | Intent | Dependencies | Acceptance |
|---|---|---|---|
| Dashboard | Snapshot and alerts | approved source, local logs | summaries reflect live selected source |
| Calculator | HSD-linked freight result, Save, Print | HSD, Freight, Audit | UI/result/print parity and transaction integrity |
| Freight Rates | View/edit history | workbook, basis | approved entries and dates retained |
| Fuel / Diesel | HSD history and PSO sync | verified HSD/PSO | missing rate does not become guessed rate |
| Daily Impact | Impact evaluation | HSD and Freight | proper effective-date basis |
| Reports | Final PDF + existing legacy flows | selected source, validated payload | final renderer outputs approved bilingual design |
| Email | Compose/preview, Outlook draft | validated payload, attachment | correct combined/market/retail tables |
| Automation | scheduled/runs | configuration, logs | failures visible |
| Settings | paths, preferences | persistent settings | validation and secure storage |
| Backup | local backup/restore | selected data | recoverable, traceable, confirmed |

## Current implementation limitations
Reports and Email have new actions that select **externally prepared approved JSON**. This is not automatic workbook-to-report mapping. Other legacy behavior may remain. Button existence != runtime validation.

## Every action
Define input, validation, dependency reads, persistence, user-visible result, error cases, export/print scope, log entry, test evidence. Preserve menu names/navigation unless user approves modifications.
