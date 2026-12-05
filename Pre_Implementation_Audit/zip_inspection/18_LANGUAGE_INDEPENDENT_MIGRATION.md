# Language-Independent Migration Guide

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Core policy
Any language is allowed if business behavior, approved outputs, source provenance, security, and test fixtures match. Python/PySide6 is one current adapter. C# .NET/WebView2, Java, JS/Electron, Rust/Tauri and other stacks are implementation choices, not requirements.

## Migration sequence
1. Freeze workbook/approved rates and capture reference outputs.
2. Implement pure domain formulas with arbitrary-precision decimal and golden test vectors.
3. Implement effective-date basis resolution and BASIS PENDING.
4. Implement Save transaction + persistence failure handling.
5. Implement HTML-equivalent Calculator views and print.
6. Implement Final PDF display schema and Email HTML contract.
7. Map confirmed source rows to display payloads; do not invent values.
8. Verify Windows printer/Outlook/Supabase and all exports.
9. Run parity tests against approved HTML/workbook/PDF reference.

## Interoperability
Stable versioned JSON schemas for calculator input/result, history, audit, Final PDF and Email payloads. Preserve data precision and dates, independent of display locale. Compatibility tests must compare inputs/outputs across implementations.
