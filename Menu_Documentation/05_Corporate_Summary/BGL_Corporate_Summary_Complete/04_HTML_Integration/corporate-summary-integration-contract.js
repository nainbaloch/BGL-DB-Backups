/*
 * BGL Corporate Summary — integration contract reference only.
 * NOT the current application's actual source file.
 * No DOM IDs, selectors, API routes, Supabase tables, or function names
 * are declared here because the live five-menu HTML was not supplied.
 *
 * Required source fields are mapped in ../05_Documentation/EXCEL_FORMULA_MAP.md.
 * The host application must bind its existing UI to the approved workbook
 * data model after its actual source has been inspected.
 */
export const CORPORATE_SUMMARY_SOURCE = Object.freeze({
  workbookSheet: "Corporate Summary",
  dependencies: ["Daily Impact", "Automation Settings", "Freight", "HSD Fuel", "Freight Recommendation"],
  sourceWorkbook: "Corporate_Summary_Source_28Oct2026.xlsx",
  htmlBindingStatus: "PENDING_ACTUAL_HTML_SOURCE"
});
