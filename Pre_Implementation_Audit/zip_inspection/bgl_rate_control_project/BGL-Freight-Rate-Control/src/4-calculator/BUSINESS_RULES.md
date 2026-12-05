# Calculator - business rules

- Only Old HSD Date auto-fills Old HSD (from HSD History); Current HSD, dates, freights, impact % are typed manually.
- Fields start empty (impact 50) so stale values never leak into a save.
- Save validates all dates and numbers, then appends - never overwrites.
- Shows the result sheet: diesel impact, % increase, 50% transfer, new retail freight, MLCF announced rate.
