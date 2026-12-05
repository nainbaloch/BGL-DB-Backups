# Project Overview

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

## Goal
Manage effective-date HSD prices and freight rates, calculate fuel-linked freight revisions, preserve separate Local/Market/Retail/Total and Expected/Actual bases, audit variance, produce approved Final PDF and Email outputs, and maintain reliable history.

## Boundaries
- Existing Windows desktop interface is an implementation, **not** the canonical business specification.
- The separate HTML Freight Rate Control Calculator and its print design are reference material; verified Excel/HSD/freight source history has higher authority.
- The report named **Final PDF Source** is the previously named Day-wise bilingual renderer; **do not add a new Monthly PDF module** as a requested final output.
- Do not treat source packages being in one ZIP as evidence of end-to-end interoperability.

## Audience
Operators, management, developers, auditors, QA, and AI implementation agents.

## Current evidence
Source: `BGL_Freight_Fuel_Menu_Integrated_Source.zip`; PDF sample: `a.pdf` dated 21-Oct-26; original workbook master and reference HTML also available. Unknown/unverified requirements are marked pending, not inferred.
