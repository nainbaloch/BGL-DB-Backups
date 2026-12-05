# Data Flow

**Project:** Bridgeline Global Logistics Pvt Ltd — BGL Freight & Fuel Management

**Status:** Source-grounded requirement/reference; implementation state explicitly identified. **Platform / language independent.**

```mermaid
flowchart TD
A[Approved Workbook / Official HSD / Management Freight] --> B[Source Validation and Provenance]
B --> C[Effective Date and Freight Basis Resolution]
C --> D{Basis verified?}
D -->|Yes| E[Full Precision Calculator]
D -->|No| P[BASIS PENDING]
E --> F[Validate Save Transaction]
P --> F
F --> G[Freight History + HSD Basis + Datewise Audit]
G --> H[Local State and Cloud Persistence Check]
H --> I{All required writes verified?}
I -->|Yes| J[Success and Refresh]
I -->|No| K[Partial Failure / Reconcile]
J --> L[Approved Display Payload Mapping]
L --> M[Final PDF Renderer]
L --> N[Email Renderer / Outlook Draft]
```

The Final PDF and Email display layers must never invent the mapping from workbook values. All exports need reproducible source snapshot/version and date selection.
