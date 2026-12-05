"""Read approved workbook display data and prepare report-renderer payloads."""
from __future__ import annotations

import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import openpyxl


EMAIL_LABELS = {
    "combined": {
        "Current Diesel": "K8",
        "Current Market Base Rate": "K9",
        "Current Retail Rate": "K10",
        "Current Combined Freight": "K11",
        "Calculated Market Rate": "K12",
        "Calculated Retail Rate": "K13",
        "Calculated Combined Freight": "K14",
        "Gap vs Recommended": "K15",
    },
    "market": {
        "Confirmed Rate": "G19",
        "Diesel Change": "G20",
        "50% Impact": "G21",
        "Calculated Rate": "G22",
        "Change vs Current": "G23",
    },
    "retail": {
        "Confirmed Rate": "Q19",
        "Original Retail Base": "Q20",
        "Original Diesel Base": "Q21",
        "Cumulative 50% Impact": "Q22",
        "Calculated Rate": "Q23",
        "Gap vs Current": "Q24",
    },
}

DAILY_COLUMNS = (
    ("A", "C", "E", "G", "I"),
    ("K", "M", "O", "Q", "S"),
)
def _required_cell(sheet, address):
    value = sheet[address].value
    if value is None or value == "":
        raise ValueError(
            f"Corporate Summary!{address} has no calculated/display value. "
            "Open and recalculate the source workbook in Excel, then retry."
        )
    return value


def _date_value(value, source):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)):
        try:
            from openpyxl.utils.datetime import from_excel

            parsed = from_excel(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"{source} contains an invalid Excel date.") from exc
        if isinstance(parsed, datetime):
            return parsed.date()
        if isinstance(parsed, date):
            return parsed
    if isinstance(value, str):
        for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%d/%m/%Y"):
            try:
                return datetime.strptime(value.strip(), fmt).date()
            except ValueError:
                continue
    raise ValueError(f"{source} contains an unsupported or invalid date.")


def _display(value):
    if isinstance(value, (int, float, Decimal)):
        return f"{value:,.2f}" if not Decimal(str(value)).is_zero() and Decimal(str(value)) % 1 else f"{value:,.0f}"
    return str(value).strip()


def build_email_payload(workbook_path: str | Path) -> dict:
    """Map the workbook's cached Corporate Summary values to the email renderer.

    Formula cells are read in data-only mode. Missing formula caches fail
    explicitly rather than producing a success-shaped email with blank values.
    """
    workbook_path = Path(workbook_path)
    workbook = openpyxl.load_workbook(workbook_path, read_only=True, data_only=True)
    try:
        if "Corporate Summary" not in workbook.sheetnames:
            raise ValueError("Source workbook is missing the Corporate Summary sheet.")
        sheet = workbook["Corporate Summary"]
        expected_labels = {
            "A8": "Current Diesel",
            "A9": "Current Market Base Rate",
            "A10": "Current Retail Rate",
            "A11": "Current Combined Freight",
            "A12": "Calculated Market Rate",
            "A13": "Calculated Retail Rate",
            "A14": "Calculated Combined Freight",
            "A15": "Gap vs Recommended",
            "A19": "Confirmed Rate",
            "A20": "Diesel Change",
            "A21": "50% Impact",
            "A22": "Calculated Rate",
            "A23": "Change vs Current",
            "K19": "Confirmed Rate",
            "K20": "Original Retail Base",
            "K21": "Original Diesel Base",
            "K22": "Cumulative 50% Impact",
            "K23": "Calculated Rate",
            "K24": "Gap vs Current",
        }
        for address, label in expected_labels.items():
            actual = str(_required_cell(sheet, address)).strip()
            if actual != label:
                raise ValueError(
                    f"Corporate Summary!{address} expected {label!r}, found {actual!r}."
                )

        location = str(_required_cell(sheet, "A5")).strip()
        report_header = str(_required_cell(sheet, "C3")).strip()
        match = re.search(r"(\d{1,2}-[A-Za-z]{3}-\d{4})$", report_header)
        if not match:
            raise ValueError("Corporate Summary!C3 does not contain a valid report date.")
        report_date = datetime.strptime(match.group(1), "%d-%b-%Y").date()

        daily = []
        seen_dates = set()
        for row in range(30, sheet.max_row + 1):
            row_dates = [sheet[f"{column}{row}"].value for column in ("A", "K")]
            if all(value in (None, "") for value in row_dates):
                break
            for date_col, diesel_col, current_col, recommended_col, impact_col in DAILY_COLUMNS:
                raw_date = sheet[f"{date_col}{row}"].value
                if raw_date in (None, ""):
                    continue
                current_date = _date_value(raw_date, f"Corporate Summary!{date_col}{row}")
                if (
                    current_date.year != report_date.year
                    or current_date.month != report_date.month
                    or current_date > report_date
                ):
                    continue
                if current_date in seen_dates:
                    raise ValueError(
                        f"Corporate Summary contains duplicate date {current_date:%d-%b-%Y}."
                    )
                seen_dates.add(current_date)
                values = (
                    sheet[f"{diesel_col}{row}"].value,
                    sheet[f"{current_col}{row}"].value,
                    sheet[f"{recommended_col}{row}"].value,
                    sheet[f"{impact_col}{row}"].value,
                )
                daily.append({
                    "Date": current_date.strftime("%d-%b-%Y"),
                    "Diesel Rs/L": _display(values[0]) if values[0] is not None else "",
                    "Current Rate": _display(values[1]) if values[1] is not None else "",
                    "Recommended": _display(values[2]) if values[2] is not None else "",
                    "Impact": _display(values[3]) if values[3] is not None else "",
                })
        if not daily:
            raise ValueError("Corporate Summary has no date-wise report rows to email.")
        daily.sort(key=lambda item: datetime.strptime(item["Date"], "%d-%b-%Y").date())
        first_date = datetime.strptime(daily[0]["Date"], "%d-%b-%Y").date()
        last_date = datetime.strptime(daily[-1]["Date"], "%d-%b-%Y").date()

        payload = {
            "report_date": report_date,
            "location": location,
            "date_range": f"{first_date:%d-%b-%Y} – {last_date:%d-%b-%Y}",
            "combined": {
                label: _required_cell(sheet, address)
                for label, address in EMAIL_LABELS["combined"].items()
            },
            "market": {
                label: _required_cell(sheet, address)
                for label, address in EMAIL_LABELS["market"].items()
            },
            "retail": {
                label: _required_cell(sheet, address)
                for label, address in EMAIL_LABELS["retail"].items()
            },
            "market_formula": _required_cell(sheet, "A26"),
            "retail_formula": _required_cell(sheet, "K26"),
            "daily": daily,
        }
        return payload
    finally:
        workbook.close()


def _format_number(value):
    amount = Decimal(str(value)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if amount == amount.to_integral_value():
        return f"{amount:,.0f}"
    return f"{amount:,.2f}"


def _period_rows(daily):
    periods = []
    for entry in daily:
        if (
            periods
            and periods[-1]["rate"] == entry["rate"]
            and entry["date"] - periods[-1]["end"] == timedelta(days=1)
        ):
            period = periods[-1]
            period["end"] = entry["date"]
            period["trips"] += entry["trips"]
            period["ton"] += entry["ton"]
            period["actual"] += entry["actual"]
            continue
        periods.append({
            "start": entry["date"],
            "end": entry["date"],
            "rate": entry["rate"],
            "trips": entry["trips"],
            "ton": entry["ton"],
            "actual": entry["actual"],
        })
    return [
        [
            f"{period['start']:%d %b} – {period['end']:%d %b}",
            _format_number(period["rate"]) if period["rate"] is not None else "MIXED",
            period["trips"],
            _format_number(period["ton"]),
            _format_number(period["actual"]),
            "",
            "",
        ]
        for period in periods
    ]


def build_final_pdf_payload(dispatch_path: str | Path, year: int, month: int):
    """Map individual dispatch rows to the Final PDF display-only contract.

    Expected values and variances remain blank until a verified historical HSD
    and freight basis is supplied. No basis is inferred from the workbook.
    """
    if month < 1 or month > 12 or year < 1900 or year > 9999:
        raise ValueError("Invalid report month or year.")

    from bgl_monthly_dispatch import read_detail

    rows, issues = read_detail(dispatch_path, year, month)
    by_date = defaultdict(list)
    for row in rows:
        by_date[row["date"]].append(row)

    daily = []
    for current_date, entries in sorted(by_date.items()):
        rates = {Decimal(str(row["rate"])) for row in entries}
        daily.append({
            "date": current_date,
            "trips": len(entries),
            "ton": sum((Decimal(str(row["ton"])) for row in entries), Decimal(0)),
            "actual": sum(
                (
                    Decimal(str(row["ton"])) * Decimal(str(row["rate"]))
                    for row in entries
                ),
                Decimal(0),
            ),
            "rate": next(iter(rates)) if len(rates) == 1 else None,
        })

    trip_count = sum(entry["trips"] for entry in daily)
    tonnage = sum((entry["ton"] for entry in daily), Decimal(0))
    actual_freight = sum((entry["actual"] for entry in daily), Decimal(0))
    day_rows = {
        str(entry["date"].day): [
            entry["trips"],
            _format_number(entry["ton"]),
            _format_number(entry["rate"]) if entry["rate"] is not None else "MIXED",
            _format_number(entry["actual"]),
            "",
            "",
            "",
        ]
        for entry in daily
    }
    payload = {
        "end_day": max(entry["date"].day for entry in daily),
        "period_rows": _period_rows(daily),
        "period_total": [
            "",
            trip_count,
            _format_number(tonnage),
            _format_number(actual_freight),
            "",
            "",
        ],
        "day_rows": day_rows,
        "kpis": [
            str(trip_count),
            _format_number(tonnage),
            _format_number(actual_freight),
            "",
            "",
        ],
        "total": (
            "BASIS PENDING — verified historical HSD/freight basis not supplied."
        ),
    }
    return payload, issues
