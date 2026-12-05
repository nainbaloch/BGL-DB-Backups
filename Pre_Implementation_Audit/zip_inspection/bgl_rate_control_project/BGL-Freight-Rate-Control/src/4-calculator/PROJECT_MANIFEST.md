# Calculator - manifest

- Source: `menu.html`, `menu.js`; built page: `dist/4-calculator/index.html` (+ `blogger-gadget.html`); navigation shows only this menu
- Element ids: `cOldDate`, `cOld`, `cNewDate`, `cNew`, `cEffectiveDate`, `cFreight`, `cImpact`, `cActual`, `rDiff`, `rPct`, `rImpact`, `rExpected`, `calcSourceResult`, `calcResult`
- Reads: hsd[] (Old HSD lookup)
- Writes: freight[], hsd[] (append only)
- Uses shared: `money pc fmtDate shortToIso getBasisFor setSaveStatus persist tab` and the data arrays
