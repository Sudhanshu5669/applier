#!/usr/bin/env python3
"""Build a fresh .xlsx of the shared Sheet from scan state (upload it to Drive to convert).

    python3 scripts/new_sheet.py out.xlsx [--applied applied.json]

--applied maps Job IDs to an "Applied by" value, e.g. {"lever:ion:...": "Sudhanshu"}.
Only for creating the Sheet the first time; after that, edit the Sheet in place.
"""

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
FONT = "Arial"
HEAD_FILL = PatternFill("solid", fgColor="1F2937")
HEAD_FONT = Font(name=FONT, bold=True, color="FFFFFF")
BODY_FONT = Font(name=FONT, size=10)
LAST_ROW = 2000

GUIDE = [
    ["How this sheet works"],
    ["Live", "Roles open now that fit at least one of us. After you apply, pick your name in Applied by. If you both applied, pick both names."],
    ["Fits", "Who the role matches, from each person's filters (cities, batch, internship or full-time)."],
    ["Posting", "Changes to Closed when the company takes the role down. Rows are never deleted."],
    ["Resume columns", "A link to that person's tailored resume for the role. Each person makes their own."],
    ["Backup", "Roles at companies that pay around ₹6–12 LPA, kept as a fallback."],
    ["Watch", "Companies with nothing open for us yet. Ones with a job API are scanned daily; the rest are checked by hand."],
    ["New finds", "Companies the weekly search turned up. Set Approve? to Yes to add them to the daily scan."],
    ["Changelog", "What the watcher added or closed, by date."],
    ["Pay", "Reported figures from public salary data (LeetCode, Glassdoor, Levels.fyi). Not offers; teams and years vary."],
]


def style_header(ws, ncols):
    for col in range(1, ncols + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
        cell.alignment = Alignment(vertical="center")
    ws.freeze_panes = "B2"
    ws.row_dimensions[1].height = 22


def fill(ws, headers, rows, widths):
    ws.append(headers)
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.font = BODY_FONT
            cell.alignment = Alignment(vertical="top", wrap_text=False)
    style_header(ws, len(headers))
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w


def col(headers, name):
    from openpyxl.utils import get_column_letter
    return get_column_letter(headers.index(name) + 1)


def job_tab(ws, headers, rows, people):
    widths = {"Company": 22, "Role": 46, "Pay": 20, "Link": 40, "Applied by": 20, "Fits": 14, "Type": 11,
              "Location": 26, "Posting": 9, "Found on": 11, "Notes": 60, "Job ID": 30}
    fill(ws, headers, rows, [widths.get(h, 24) for h in headers])
    last = col(headers, headers[-1])
    applied, posting = col(headers, "Applied by"), col(headers, "Posting")
    options = people + [" + ".join(people)] if len(people) == 2 else people
    dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True,
                        showErrorMessage=False)
    dv.add(f"{applied}2:{applied}{LAST_ROW}")
    ws.add_data_validation(dv)
    dv2 = DataValidation(type="list", formula1='"Open,Closed"', allow_blank=True)
    dv2.add(f"{posting}2:{posting}{LAST_ROW}")
    ws.add_data_validation(dv2)
    span = f"A2:{last}{LAST_ROW}"
    ws.conditional_formatting.add(span, FormulaRule(formula=[f'${posting}2="Closed"'],
                                                    font=Font(color="9AA0A6"), stopIfTrue=True))
    ws.conditional_formatting.add(span, FormulaRule(formula=[f'LEN(${applied}2)>0'],
                                                    fill=PatternFill("solid", bgColor="E6F4EA")))
    ws.auto_filter.ref = f"A1:{last}{max(ws.max_row, 2)}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--applied")
    a = ap.parse_args()

    team = tomllib.loads((ROOT / "team.toml").read_text())
    people = team["sheet"]["people"]
    companies = {c["id"]: c for c in json.loads((ROOT / "data" / "companies.json").read_text())}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sheet_rows.py"), "--all"],
                       capture_output=True, text=True, check=True)
    data = json.loads(r.stdout)
    headers = data["headers"]
    applied = json.loads(Path(a.applied).read_text()) if a.applied else {}
    i_id, i_applied, i_co = headers.index("Job ID"), headers.index("Applied by"), headers.index("Company")
    name_to_tier = {c["name"]: c.get("tier", 0) for c in companies.values()}

    def prep(rows):
        for row in rows:
            row[i_applied] = applied.get(row[i_id], "")
        return sorted(rows, key=lambda row: (-name_to_tier.get(row[i_co], 0), row[i_co], row[1]))

    wb = Workbook()
    live = wb.active
    live.title = "Live"
    job_tab(live, headers, prep(data["live"]), people)
    job_tab(wb.create_sheet("Backup"), headers, prep(data["backup"]), people)

    watch = wb.create_sheet("Watch")
    fill(watch, data["watch_headers"], data["watch"], [26, 20, 46, 30, 10, 18, 70])
    watch.auto_filter.ref = f"A1:G{watch.max_row}"

    finds = wb.create_sheet("New finds")
    fh = ["Company", "Why it fits", "Open roles now", "Pay", "Careers page", "Approve?"]
    fill(finds, fh, [], [24, 50, 40, 20, 40, 10])
    dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    dv.add(f"F2:F{LAST_ROW}")
    finds.add_data_validation(dv)

    log = wb.create_sheet("Changelog")
    seed = [[data["changelog"][0][0], "Created", f"{len(data['live'])} live roles", "", ""]] if data["changelog"] else []
    fill(log, ["Date", "Change", "Company", "Role", "Link"], seed, [11, 9, 24, 50, 50])

    guide = wb.create_sheet("Guide")
    for row in GUIDE:
        guide.append(row)
    guide["A1"].font = Font(name=FONT, bold=True, size=13)
    for row in guide.iter_rows(min_row=2):
        row[0].font = Font(name=FONT, bold=True, size=10)
        if len(row) > 1:
            row[1].font = BODY_FONT
    guide.column_dimensions["A"].width = 16
    guide.column_dimensions["B"].width = 110

    wb.save(a.out)
    print(f"{a.out}: {len(data['live'])} live, {len(data['backup'])} backup, {len(data['watch'])} watch")


if __name__ == "__main__":
    main()
