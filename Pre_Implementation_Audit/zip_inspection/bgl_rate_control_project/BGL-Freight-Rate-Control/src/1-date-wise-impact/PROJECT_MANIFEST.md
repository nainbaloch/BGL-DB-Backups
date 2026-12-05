# Date wise Impact - manifest

- Source: `menu.html`, `menu.js`; built page: `dist/1-date-wise-impact/index.html` (+ `blogger-gadget.html`); navigation shows only this menu
- Element ids: `latest`, `latestHsd`, `recFreight`, `recDiff`, `trailSubtitle`, `trailRows`, `from`, `to`, `month`, `status`, `fuel`, `impact`, `auditRows`
- Reads: freight[], hsd[], basis{}
- Writes: freight[] (Delete only)
- Uses shared: `money pc fmtDate shortToIso getBasisFor setSaveStatus persist tab` and the data arrays
