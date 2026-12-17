"""Builds the Talk Your Bills Down savings tracker (Excel / Google Sheets compatible).
Usage: python3 build/make-tracker.py
"""
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).resolve().parent.parent / "product" / "Talk-Your-Bills-Down-Savings-Tracker.xlsx"

GREEN = "0B3B2E"
GREEN_MID = "1F8A63"
GREEN_LIGHT = "E3F1EA"
GREEN_50 = "F2F8F5"
GOLD = "F2B705"
GOLD_SOFT = "FFF3C4"
CORAL_SOFT = "FDECEB"
GREY = "7A857F"
LINE = Side(style="thin", color="D6DFDA")
BORDER = Border(bottom=LINE, top=LINE, left=LINE, right=LINE)
FONT = "Arial"

MONEY = '"$"#,##0.00;[Red]-"$"#,##0.00'
DATE = "mmm d, yyyy"
N_ROWS = 40  # data rows in My Bills / Call Log

wb = Workbook()


def title_block(ws, title, subtitle, width_cols):
    ws.sheet_view.showGridLines = False
    ws.row_dimensions[1].height = 38
    ws.row_dimensions[2].height = 22
    for c in range(1, width_cols + 1):
        ws.cell(row=1, column=c).fill = PatternFill("solid", fgColor=GREEN)
        ws.cell(row=2, column=c).fill = PatternFill("solid", fgColor=GREEN)
    ws["A1"] = title
    ws["A1"].font = Font(name=FONT, size=18, bold=True, color="FFFFFF")
    ws["A1"].alignment = Alignment(vertical="center", indent=1)
    ws["A2"] = subtitle
    ws["A2"].font = Font(name=FONT, size=10, color="CFE7DB")
    ws["A2"].alignment = Alignment(vertical="top", indent=1)


def header_row(ws, row, headers, widths):
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = Font(name=FONT, bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor=GREEN_MID)
        c.alignment = Alignment(vertical="center", horizontal="left", wrap_text=True, indent=1)
        c.border = BORDER
        ws.column_dimensions[c.column_letter].width = w
    ws.row_dimensions[row].height = 32


# ---------------------------------------------------------------- Start Here
ws = wb.active
ws.title = "Start Here"
title_block(ws, "Talk Your Bills Down · Savings Tracker", "Internet & Phone Edition · works in Google Sheets and Excel", 3)
ws.column_dimensions["A"].width = 6
ws.column_dimensions["B"].width = 34
ws.column_dimensions["C"].width = 80
steps = [
    ("1", "My Bills", "Add one row per bill: what you paid before, what you pay now, and when the deal ends. Savings and reminders are calculated for you."),
    ("2", "Call Log", "Write down every call or chat: rep name, reference number and what was promised. This is your proof if a discount doesn't show up."),
    ("3", "Dashboard", "See your total savings per month and per year, which bills you've won, and which calls are coming up."),
    ("", "", ""),
    ("★", "Example rows", "The first 3 rows in My Bills and Call Log are examples (marked 'Example' in Notes). Overwrite or delete them when you start."),
    ("★", "Only type in white cells", "Green-tinted columns are calculated automatically. Please don't type in them."),
    ("★", "Google Sheets", "Open sheets.google.com › File › Import › Upload this file › 'Replace spreadsheet' or 'Insert new sheet(s)'. Or upload it to Google Drive and open it with Google Sheets."),
    ("★", "Currency", "Amounts use $ by default. To change it: select the money columns › Format › Number › Currency (choose £, €, C$, A$…)."),
]
r = 4
for n, head, text in steps:
    ws.cell(row=r, column=1, value=n).font = Font(name=FONT, bold=True, size=13, color=GOLD if n == "★" else GREEN_MID)
    ws.cell(row=r, column=2, value=head).font = Font(name=FONT, bold=True, size=11, color=GREEN)
    c = ws.cell(row=r, column=3, value=text)
    c.font = Font(name=FONT, size=10.5, color="1B1F1D")
    c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.cell(row=r, column=1).alignment = Alignment(horizontal="center", vertical="top")
    ws.cell(row=r, column=2).alignment = Alignment(vertical="top")
    ws.row_dimensions[r].height = 34 if text else 10
    r += 1
ws.cell(row=r + 1, column=2, value="Not affiliated with any provider. No specific savings guaranteed. For personal use only.").font = Font(name=FONT, size=9, italic=True, color=GREY)

# ---------------------------------------------------------------- My Bills
wsb = wb.create_sheet("My Bills")
title_block(wsb, "My Bills", "One row per bill. Fill in the white cells; the green columns calculate themselves.", 12)
headers = ["Bill", "Category", "Provider", "Old price / month", "New price / month", "Saved / month",
           "Saved / year", "Deal or contract ends", "Call by (30 days before)", "Reminder", "Status", "Notes"]
widths = [22, 13, 18, 14, 14, 14, 14, 16, 16, 22, 17, 34]
HR = 4
header_row(wsb, HR, headers, widths)
first, last = HR + 1, HR + N_ROWS

examples = [
    ("Home internet", "Internet", "Example ISP", 89.99, 64.99, date(2027, 12, 31), "Saved!", "Example: Script B, matched competitor"),
    ("Mobile – 2 lines", "Mobile", "Example Mobile", 120.00, 95.00, date(2027, 9, 30), "Saved!", "Example: right-sized data (Script E)"),
    ("Streaming", "Streaming", "Example Stream", 22.99, None, None, "To call", "Example: rotate, cancel in March"),
]
calc_fill = PatternFill("solid", fgColor=GREEN_50)
for i in range(N_ROWS):
    row = first + i
    D, E, F, H, I = (f"{c}{row}" for c in "DEFHI")
    wsb[f"F{row}"] = f'=IF(OR({D}="",{E}=""),"",{D}-{E})'
    wsb[f"G{row}"] = f'=IF({F}="","",{F}*12)'
    wsb[f"I{row}"] = f'=IF({H}="","",{H}-30)'
    wsb[f"J{row}"] = (f'=IF({I}="","",IF({I}-TODAY()<0,IF({H}-TODAY()<0,"Deal ended: call now","Call now"),'
                      f'IF({I}-TODAY()<=30,"Call in "&({I}-TODAY())&" days","OK")))')
    for col in range(1, 13):
        c = wsb.cell(row=row, column=col)
        c.border = BORDER
        c.font = Font(name=FONT, size=10)
        c.alignment = Alignment(vertical="center", indent=1)
        if col in (6, 7, 9, 10):
            c.fill = calc_fill
    for col in "DEFG":
        wsb[f"{col}{row}"].number_format = MONEY
    for col in "HI":
        wsb[f"{col}{row}"].number_format = DATE
    wsb[f"F{row}"].font = Font(name=FONT, size=10, bold=True, color=GREEN_MID)
    wsb[f"G{row}"].font = Font(name=FONT, size=10, bold=True, color=GREEN)
    wsb.row_dimensions[row].height = 22

for i, (bill, cat, prov, old, new, end, status, note) in enumerate(examples):
    row = first + i
    wsb[f"A{row}"], wsb[f"B{row}"], wsb[f"C{row}"] = bill, cat, prov
    wsb[f"D{row}"] = old
    if new is not None:
        wsb[f"E{row}"] = new
    if end is not None:
        wsb[f"H{row}"] = end
    wsb[f"K{row}"], wsb[f"L{row}"] = status, note
    for col in "ABCKL":
        wsb[f"{col}{row}"].font = Font(name=FONT, size=10, italic=True, color=GREY)

# totals row
tr = last + 1
wsb[f"A{tr}"] = "TOTAL"
wsb[f"D{tr}"] = f'=SUMIFS(D{first}:D{last},E{first}:E{last},"<>")'
wsb[f"E{tr}"] = f'=SUMIFS(E{first}:E{last},D{first}:D{last},"<>")'
wsb[f"F{tr}"] = f"=SUM(F{first}:F{last})"
wsb[f"G{tr}"] = f"=SUM(G{first}:G{last})"
for col in range(1, 13):
    c = wsb.cell(row=tr, column=col)
    c.fill = PatternFill("solid", fgColor=GOLD_SOFT)
    c.font = Font(name=FONT, bold=True, size=11, color=GREEN)
    c.border = BORDER
    c.alignment = Alignment(vertical="center", indent=1)
for col in "DEFG":
    wsb[f"{col}{tr}"].number_format = MONEY
wsb.row_dimensions[tr].height = 26

dv_cat = DataValidation(type="list", formula1='"Internet,Mobile,TV,Streaming,Landline,Other"', allow_blank=True)
dv_status = DataValidation(type="list", formula1='"To call,Waiting for reply,Saved!,No change,Switched"', allow_blank=True)
wsb.add_data_validation(dv_cat)
wsb.add_data_validation(dv_status)
dv_cat.add(f"B{first}:B{last}")
dv_status.add(f"K{first}:K{last}")

# conditional formatting on reminder + status
wsb.conditional_formatting.add(f"J{first}:J{last}", FormulaRule(formula=[f'LEFT(J{first},4)="Call"'], fill=PatternFill("solid", fgColor=GOLD_SOFT), font=Font(bold=True, color="7A5D00")))
wsb.conditional_formatting.add(f"J{first}:J{last}", FormulaRule(formula=[f'LEFT(J{first},4)="Deal"'], fill=PatternFill("solid", fgColor=CORAL_SOFT), font=Font(bold=True, color="D9534F")))
wsb.conditional_formatting.add(f"K{first}:K{last}", FormulaRule(formula=[f'OR(K{first}="Saved!",K{first}="Switched")'], fill=PatternFill("solid", fgColor=GREEN_LIGHT), font=Font(bold=True, color=GREEN)))
wsb.freeze_panes = f"B{first}"

# ---------------------------------------------------------------- Call Log
wsl = wb.create_sheet("Call Log")
title_block(wsl, "Call Log", "Write it down during the call. If a promised price doesn't show up on your bill, this is your proof.", 9)
lh = ["Date", "Provider", "Rep name", "Reference #", "Script used", "What they offered", "New price / month", "Confirmed in writing?", "Next step"]
lw = [14, 18, 14, 16, 22, 40, 15, 14, 30]
header_row(wsl, HR, lh, lw)
log_examples = [
    (date(2027, 1, 12), "Example ISP", "Jordan", "EX-12345", "B · Competitor Match", "Example: $25/month off for 12 months, same speed", 64.99, "Yes", "Check next bill"),
    (date(2027, 1, 14), "Example Mobile", "Sam", "EX-67890", "E · Right-size my plan", "Example: moved 2 lines to 15 GB plan", 95.00, "Yes", "Check next bill"),
    (date(2027, 1, 20), "Example Stream", "—", "—", "H · Streaming Rotation", "Example: cancel after current season", None, "No", "Cancel by Mar 1"),
]
for i in range(N_ROWS):
    row = first + i
    for col in range(1, 10):
        c = wsl.cell(row=row, column=col)
        c.border = BORDER
        c.font = Font(name=FONT, size=10)
        c.alignment = Alignment(vertical="center", indent=1, wrap_text=(col == 6))
    wsl[f"A{row}"].number_format = DATE
    wsl[f"G{row}"].number_format = MONEY
    wsl.row_dimensions[row].height = 22
for i, ex in enumerate(log_examples):
    row = first + i
    for col, v in enumerate(ex, start=1):
        if v is not None:
            c = wsl.cell(row=row, column=col, value=v)
            c.font = Font(name=FONT, size=10, italic=True, color=GREY)
dv_script = DataValidation(type="list", formula1='"A · Loyalty Review,B · Competitor Match,C · Retention Route,D · Kill the Fees,E · Right-size my plan,F · Phone paid off,G · Shrink TV package,H · Streaming Rotation,Chat / email"', allow_blank=True)
dv_yes = DataValidation(type="list", formula1='"Yes,No,Requested"', allow_blank=True)
wsl.add_data_validation(dv_script)
wsl.add_data_validation(dv_yes)
dv_script.add(f"E{first}:E{last}")
dv_yes.add(f"H{first}:H{last}")
wsl.conditional_formatting.add(f"H{first}:H{last}", FormulaRule(formula=[f'H{first}="No"'], fill=PatternFill("solid", fgColor=CORAL_SOFT), font=Font(bold=True, color="D9534F")))
wsl.freeze_panes = f"A{first}"

# ---------------------------------------------------------------- Dashboard
wsd = wb.create_sheet("Dashboard", 1)
title_block(wsd, "Dashboard", "Your savings at a glance. Everything here updates automatically.", 6)
for col, w in zip("ABCDEF", [4, 30, 20, 4, 30, 20]):
    wsd.column_dimensions[col].width = w
B = f"'My Bills'!"
rng = lambda c: f"{B}${c}${first}:${c}${last}"

def kpi(row, col_label, col_val, label, formula, fmt, big=True):
    lc = wsd[f"{col_label}{row}"]
    lc.value = label
    lc.font = Font(name=FONT, size=10, bold=True, color=GREY)
    lc.alignment = Alignment(vertical="bottom")
    vc = wsd[f"{col_label}{row+1}"]
    vc.value = formula
    vc.number_format = fmt
    vc.font = Font(name=FONT, size=24 if big else 16, bold=True, color=GREEN)
    vc.alignment = Alignment(vertical="center")
    for rr in (row, row + 1):
        for cc in (col_label, col_val):
            wsd[f"{cc}{rr}"].fill = PatternFill("solid", fgColor=GREEN_50)
    wsd.row_dimensions[row + 1].height = 40

kpi(4, "B", "C", "SAVED PER MONTH", f"=SUM({rng('F')})", MONEY)
kpi(4, "E", "F", "SAVED PER YEAR", f"=SUM({rng('G')})", MONEY)
kpi(7, "B", "C", "BILLS TRACKED", f"=COUNTA({rng('A')})", "0", big=False)
kpi(7, "E", "F", "BILLS WON (Saved! or Switched)", f'=COUNTIF({rng("K")},"Saved!")+COUNTIF({rng("K")},"Switched")', "0", big=False)
kpi(10, "B", "C", "CALLS DUE IN NEXT 30 DAYS", f'=COUNTIFS({rng("I")},">="&TODAY(),{rng("I")},"<="&(TODAY()+30))', "0", big=False)
kpi(10, "E", "F", "OVERDUE: CALL NOW", f'=COUNTIFS({rng("I")},"<"&TODAY())', "0", big=False)
wsd["F11"].font = Font(name=FONT, size=16, bold=True, color="D9534F")

wsd["B14"] = "Savings per year by category"
wsd["B14"].font = Font(name=FONT, size=12, bold=True, color=GREEN)
wsd["B15"], wsd["C15"] = "Category", "Saved / year"
for c in ("B15", "C15"):
    wsd[c].font = Font(name=FONT, bold=True, color="FFFFFF")
    wsd[c].fill = PatternFill("solid", fgColor=GREEN_MID)
cats = ["Internet", "Mobile", "TV", "Streaming", "Landline", "Other"]
for i, cat in enumerate(cats):
    row = 16 + i
    wsd[f"B{row}"] = cat
    wsd[f"C{row}"] = f'=SUMIF({rng("B")},B{row},{rng("G")})'
    wsd[f"C{row}"].number_format = MONEY
    for c in (f"B{row}", f"C{row}"):
        wsd[c].border = BORDER
        wsd[c].font = Font(name=FONT, size=10)
chart = BarChart()
chart.type = "bar"
chart.style = 10
chart.title = "Saved per year"
chart.legend = None
chart.y_axis.numFmt = '"$"#,##0'
chart.add_data(Reference(wsd, min_col=3, min_row=15, max_row=21), titles_from_data=True)
chart.set_categories(Reference(wsd, min_col=2, min_row=16, max_row=21))
chart.series[0].graphicalProperties.solidFill = GREEN_MID
chart.height, chart.width = 7.5, 13
wsd.add_chart(chart, "E14")

wsd["B24"] = "Tip: Review every bill once a year. Put the 'Call by' dates in your phone calendar."
wsd["B24"].font = Font(name=FONT, size=10, italic=True, color=GREY)

for sheet in wb.worksheets:
    sheet.page_setup.orientation = "landscape"
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0

OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print("wrote", OUT)
