---
name: bgl-freight-fuel
description: Daily ops workflow for BGL Freight & Fuel WPF app. Use when user says "daily ops", "subah ka kaam", "open app and check rates", "tonnage entry", "freight impact report", "db backup", or any routine app task. Covers: app launch, HSD/freight rate check, tonnage entry, Freight Impact report generation, PDF export, DB backup — all via plugin MCP tools.
---

# BGL Freight & Fuel Daily Ops Skill

## Trigger
User phrases: "daily ops", "subah ka routine", "app kholo aur check karo", "tonnage daalo", "report banao", "backup lo"

## Workflow Steps (run in order)

### 1. App Launch & Status
- Call `app_start` to launch WPF exe
- Call `app_status` to confirm running
- Call `window_activate` to bring to front

### 2. Rate Check (Dashboard)
- `db_query`: `SELECT * FROM hsd_rates ORDER BY date DESC LIMIT 1` → today's HSD
- `db_query`: `SELECT * FROM freight_rates WHERE is_active=1 ORDER BY date DESC` → active freight rates

### 3. Tonnage Entry (Daily Impact)
- User provides: date, market_tons, retail_tons, trips
- `db_exec`: `INSERT INTO daily_impact (date, market_tons, retail_tons, trips) VALUES (?, ?, ?, ?)`
- Verify with `db_query`: `SELECT * FROM daily_impact WHERE date=?`

### 4. Freight Impact Report
- `db_query`: Get freight rates + daily_impact for date range
- Calculate actual vs expected per day
- `db_query`: `SELECT * FROM freight_rates WHERE date BETWEEN ? AND ?`
- `db_query`: `SELECT * FROM daily_impact WHERE date BETWEEN ? AND ?`

### 5. PDF Export / Print
- App has built-in print → user clicks Print in Freight Impact tab
- Or call `db_backup` for data backup

### 6. DB Backup
- `db_backup` with optional dest_dir

## Example Prompt
"subah ka routine chalao — app kholo, aaj ki HSD aur freight rates dikhao, 06-Nov ka tonnage 300/5 market/retail daalo, Freight Impact report banao Nov ke liye, DB backup lo"

## Output
Step-by-step results with data shown at each step. Final summary with backup path.