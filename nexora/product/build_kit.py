#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the NEXORA GROWTH KIT deliverables.

Outputs (product/dist/):
  NEXORA-Growth-Kit-v1.0/ES/  NEXORA-Growth-Kit-ES.xlsx, NEXORA-Manual-ES.(md|html|pdf), NEXORA-Prompts-ES.(md|html|pdf), csv/
  NEXORA-Growth-Kit-v1.0/EN/  (same in English)
  NEXORA-Growth-Kit-v1.0.zip  → upload this file to your checkout platform (Lemon Squeezy, Gumroad…)
Free demos are written to static/downloads/ (published with the website).

Requires: Python 3.9+, openpyxl. PDFs need Node + Playwright (optional: skipped with a warning if missing).
"""
import csv
import datetime as dt
import html
import importlib
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "content"))

VERSION = "1.0"
KIT_DIRNAME = f"NEXORA-Growth-Kit-v{VERSION}"
DIST = os.path.join(HERE, "dist")
DEMO_DIR = os.path.join(ROOT, "static", "downloads")

HEADER_ROW = 4
FIRST = 5
CAPACITY = 300  # rows prepared with validations/formulas
LAST = FIRST + CAPACITY - 1

# Brand palette
NAVY, VIOLET, CYAN, LAVENDER, WHITE = "111827", "6366F1", "22D3EE", "A5B4FC", "F8FAFC"
EXAMPLE_FILL = PatternFill("solid", fgColor="EEF0FF")
FORMULA_FILL = PatternFill("solid", fgColor="F1F5F9")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
TITLE_FILL = PatternFill("solid", fgColor=NAVY)
BAND_FILL = PatternFill("solid", fgColor=VIOLET)
FONT = "Arial"
thin = Side(style="thin", color="D9DEEA")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP_TOP = Alignment(wrap_text=True, vertical="top")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(lang):
    return importlib.import_module(f"kit_{lang}")


# ---------------------------------------------------------------- helpers
def q(name):
    """Quote a sheet name for formulas."""
    return "'" + name.replace("'", "''") + "'"


def title_block(ws, title, subtitle, ncols, banner=None):
    ws.sheet_view.showGridLines = False
    last = get_column_letter(max(ncols, 2))
    ws.merge_cells(f"A1:{last}1")
    c = ws["A1"]
    c.value = title
    c.font = Font(name=FONT, size=16, bold=True, color=WHITE)
    c.fill = TITLE_FILL
    c.alignment = Alignment(vertical="center", indent=1)
    ws.row_dimensions[1].height = 34
    for col in range(2, max(ncols, 2) + 1):
        ws.cell(row=1, column=col).fill = TITLE_FILL
    ws.merge_cells(f"A2:{last}2")
    s = ws["A2"]
    s.value = banner or subtitle
    s.font = Font(name=FONT, size=10, italic=True, color="4B5563" if not banner else VIOLET, bold=bool(banner))
    s.alignment = Alignment(wrap_text=True, vertical="center", indent=1)
    ws.row_dimensions[2].height = 30


def header_row(ws, headers, widths=None, row=HEADER_ROW):
    for i, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = Font(name=FONT, bold=True, color=WHITE, size=10)
        c.fill = HEAD_FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BORDER
        if widths:
            ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    ws.row_dimensions[row].height = 32
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def to_value(v):
    if isinstance(v, str) and DATE_RE.match(v):
        return dt.date.fromisoformat(v)
    return v


def write_rows(ws, rows, start_col=1, example=True, first=FIRST):
    for r, row in enumerate(rows):
        for ci, v in enumerate(row):
            c = ws.cell(row=first + r, column=start_col + ci, value=to_value(v))
            c.font = Font(name=FONT, size=10, italic=example, color="312E81" if example else "111827")
            if example:
                c.fill = EXAMPLE_FILL
            c.alignment = WRAP_TOP
            c.border = BORDER
            if isinstance(c.value, dt.date):
                c.number_format = "yyyy-mm-dd"


def blank_grid(ws, ncols, start, end):
    for r in range(start, end + 1):
        for ci in range(1, ncols + 1):
            c = ws.cell(row=r, column=ci)
            if c.value is None:
                c.border = BORDER
                c.alignment = WRAP_TOP
                c.font = Font(name=FONT, size=10)


def add_list_validation(ws, col_letter, list_ref, first=FIRST, last=LAST):
    dv = DataValidation(type="list", formula1=list_ref, allow_blank=True, showErrorMessage=False)
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{first}:{col_letter}{last}")


def formula_col(ws, col, template, first=FIRST, last=LAST, fmt=None):
    for r in range(first, last + 1):
        c = ws.cell(row=r, column=col, value=template.format(r=r))
        c.fill = FORMULA_FILL
        c.font = Font(name=FONT, size=10, color="334155")
        c.border = BORDER
        if fmt:
            c.number_format = fmt


# ---------------------------------------------------------------- sheets
LIST_KEYS = ["lead_status", "sources", "channels", "formats", "pillars", "content_status", "priority", "campaign_status"]


def build_lists(wb, K):
    ws = wb.create_sheet(K.SHEETS["lists"])
    refs = {}
    for i, key in enumerate(LIST_KEYS, start=1):
        col = get_column_letter(i)
        ws.cell(row=1, column=i, value=K.LISTS["list_titles"][i - 1]).font = Font(name=FONT, bold=True)
        values = K.LISTS[key]
        for j, v in enumerate(values, start=2):
            ws.cell(row=j, column=i, value=v)
        ws.column_dimensions[col].width = 22
        refs[key] = f"{q(K.SHEETS['lists'])}!${col}$2:${col}${len(values) + 1}"
    ws.sheet_state = "hidden"
    return refs


def build_start(ws, sheetnames, K, demo=False):
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 90
    for col in "ABC":
        ws[f"{col}1"].fill = TITLE_FILL
        ws[f"{col}2"].fill = TITLE_FILL
    ws["B1"].value = K.UI["title"] + (" · DEMO" if demo else "")
    ws["B1"].font = Font(name=FONT, size=22, bold=True, color=WHITE)
    ws["B2"].value = K.UI["slogan"] + "   ·   " + K.UI["version"]
    ws["B2"].font = Font(name=FONT, size=11, color=CYAN, bold=True)
    ws.row_dimensions[1].height = 44
    ws.row_dimensions[2].height = 24
    r = 4
    if demo:
        ws.cell(row=r, column=2, value=K.UI["demo_banner"]).font = Font(name=FONT, bold=True, color=VIOLET, size=11)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 2
    S = K.START
    c = ws.cell(row=r, column=2, value=S["intro"])
    c.font = Font(name=FONT, size=11)
    c.alignment = Alignment(wrap_text=True)
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws.row_dimensions[r].height = 32
    r += 2

    def section(title):
        nonlocal r
        cc = ws.cell(row=r, column=2, value=title)
        cc.font = Font(name=FONT, size=13, bold=True, color=VIOLET)
        r += 1

    def lines(items):
        nonlocal r
        for it in items:
            cc = ws.cell(row=r, column=2, value=it)
            cc.font = Font(name=FONT, size=10)
            cc.alignment = Alignment(wrap_text=True, vertical="top")
            ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
            ws.row_dimensions[r].height = 18 if len(it) < 120 else 30
            r += 1
        r += 1

    section(S["how_title"])
    lines(S["how"])
    section(S["index_title"])
    for key, desc in S["index"]:
        name = K.SHEETS[key]
        if name not in sheetnames:
            continue
        a = ws.cell(row=r, column=2, value=name)
        a.hyperlink = f"#{q(name)}!A1"
        a.font = Font(name=FONT, size=10, bold=True, color=VIOLET, underline="single")
        d = ws.cell(row=r, column=3, value=desc)
        d.font = Font(name=FONT, size=10)
        d.alignment = Alignment(wrap_text=True)
        r += 1
    r += 1
    section(S["routine_title"])
    lines(S["routine"])
    section(S["legend_title"])
    legend_fills = [None, EXAMPLE_FILL, FORMULA_FILL, None]
    for i, it in enumerate(S["legend"]):
        cc = ws.cell(row=r, column=2, value=it)
        cc.font = Font(name=FONT, size=10, italic=(i == 1))
        if legend_fills[i]:
            cc.fill = legend_fills[i]
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 1
    r += 1
    for it in (S["ai_note"], S["license"]):
        cc = ws.cell(row=r, column=2, value=it)
        cc.font = Font(name=FONT, size=9, italic=True, color="4B5563")
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        r += 1
    return ws


def build_calendar(wb, K, refs, demo=False):
    C = K.CALENDAR
    ws = wb.create_sheet(K.SHEETS["calendar"])
    n = len(C["headers"])
    title_block(ws, f"01 · AI CONTENT STUDIO — {K.SHEETS['calendar'][3:]}", K.UI["example_note"], n,
                banner=K.UI["demo_banner"] if demo else None)
    ws["A3"].value = K.UI["start_date"]
    ws["A3"].font = Font(name=FONT, bold=True, size=10)
    ws.merge_cells("A3:B3")
    ws["C3"].value = dt.date(2026, 1, 5)
    ws["C3"].number_format = "yyyy-mm-dd"
    ws["C3"].font = Font(name=FONT, bold=True, color=VIOLET)
    ws["C3"].border = Border(bottom=Side(style="medium", color=VIOLET))
    header_row(ws, C["headers"], C["widths"])
    days = 30
    write_rows(ws, C["examples"], start_col=2)
    formula_col(ws, 1, f"=$C$3+{{r}}-{FIRST}", last=FIRST + days - 1, fmt="ddd dd/mm")
    blank_grid(ws, n, FIRST, FIRST + days - 1)
    add_list_validation(ws, "B", refs["channels"], last=FIRST + days - 1)
    add_list_validation(ws, "C", refs["formats"], last=FIRST + days - 1)
    add_list_validation(ws, "D", refs["pillars"], last=FIRST + days - 1)
    add_list_validation(ws, "I", refs["content_status"], last=FIRST + days - 1)
    return ws


def simple_table(wb, K, key, module_label, refs, validations=(), example=True, rows=None, banner=None):
    T = getattr(K, key.upper())
    ws = wb.create_sheet(K.SHEETS[key])
    n = len(T["headers"])
    note = K.UI["example_note"] if example else K.START["ai_note"]
    title_block(ws, f"{module_label} — {K.SHEETS[key][3:]}", note, n, banner=banner)
    header_row(ws, T["headers"], T["widths"])
    data = rows if rows is not None else T.get("examples", T.get("rows"))
    write_rows(ws, data, example=example)
    blank_grid(ws, n, FIRST, FIRST + max(len(data) + 20, 30))
    for col, ref in validations:
        add_list_validation(ws, col, refs[ref])
    return ws


def build_leads(wb, K, refs, demo=False):
    ws = simple_table(wb, K, "leads", "03 · LEAD TRACKER", refs,
                      validations=[("F", "sources"), ("I", "lead_status")],
                      banner=K.UI["demo_banner"] if demo else None)
    formula_col(ws, 12, '=IF(K{r}="","",K{r}-TODAY())', fmt="0")
    for r in range(FIRST, LAST + 1):
        ws.cell(row=r, column=2).number_format = "yyyy-mm-dd"
        ws.cell(row=r, column=11).number_format = "yyyy-mm-dd"
        ws.cell(row=r, column=8).number_format = '#,##0 "€"'
    won, lost = K.LISTS["won"], K.LISTS["lost"]
    red = PatternFill("solid", fgColor="FEE2E2")
    ws.conditional_formatting.add(
        f"A{FIRST}:M{LAST}",
        FormulaRule(formula=[f'AND($K{FIRST}<>"",$K{FIRST}<TODAY(),$I{FIRST}<>"{won}",$I{FIRST}<>"{lost}")'],
                    fill=red, font=Font(color="991B1B")))
    ws.conditional_formatting.add(
        f"I{FIRST}:I{LAST}",
        FormulaRule(formula=[f'$I{FIRST}="{won}"'], fill=PatternFill("solid", fgColor="DCFCE7")))
    ws.auto_filter.ref = f"A{HEADER_ROW}:M{LAST}"
    return ws


def build_results(wb, K, refs):
    ws = simple_table(wb, K, "results", "02 · CAMPAIGN BUILDER", refs, validations=[("C", "channels")])
    formula_col(ws, 10, '=IF(AND(ISNUMBER(F{r}),F{r}>0),I{r}/F{r},"")', fmt='0.00 "€"')
    return ws


def build_campaigns(wb, K, refs):
    ws = simple_table(wb, K, "campaigns", "02 · CAMPAIGN BUILDER", refs, validations=[("L", "campaign_status")])
    for r in range(FIRST, LAST + 1):
        ws.cell(row=r, column=8).number_format = "yyyy-mm-dd"
        ws.cell(row=r, column=9).number_format = "yyyy-mm-dd"
    return ws


def build_metrics(wb, K, refs):
    ws = simple_table(wb, K, "metrics", "06 · GROWTH DASHBOARD", refs)
    formula_col(ws, 9, '=IF(AND(ISNUMBER(E{r}),E{r}>0),G{r}/E{r},"")', last=FIRST + 59, fmt="0%")
    for r in range(FIRST, FIRST + 60):
        ws.cell(row=r, column=1).number_format = "yyyy-mm-dd"
    return ws


def build_qa(wb, K, key, module_label, pairs):
    ws = wb.create_sheet(K.SHEETS[key])
    title_block(ws, f"{module_label} — {K.SHEETS[key][3:]}", K.UI["example_note"], 3)
    first_label = K.UI["question"] if key == "icp" else K.UI["field"]
    header_row(ws, [first_label, K.UI["your_answer"], K.UI["example_col"]], [46, 60, 60])
    r = FIRST
    for label, ex in pairs:
        if ex is None:
            for col in range(1, 4):
                c = ws.cell(row=r, column=col)
                c.fill = BAND_FILL
            ws.cell(row=r, column=1, value=label).font = Font(name=FONT, bold=True, color=WHITE)
        else:
            a = ws.cell(row=r, column=1, value=label)
            a.font = Font(name=FONT, bold=True, size=10)
            a.alignment = WRAP_TOP
            b = ws.cell(row=r, column=2)
            b.border = Border(left=thin, right=thin, top=thin, bottom=Side(style="medium", color=LAVENDER))
            b.alignment = WRAP_TOP
            c = ws.cell(row=r, column=3, value=ex)
            c.font = Font(name=FONT, italic=True, size=10, color="312E81")
            c.fill = EXAMPLE_FILL
            c.alignment = WRAP_TOP
            ws.row_dimensions[r].height = 36 if len(ex) < 90 else 64
        r += 1
    return ws


def build_dashboard(wb, K):
    D = K.DASHBOARD
    S = K.SHEETS
    ws = wb.create_sheet(S["dashboard"])
    title_block(ws, f"06 · {D['title'].upper()}", D["subtitle"], 9)
    for col in range(1, 10):
        ws.column_dimensions[get_column_letter(col)].width = 15
    ws.column_dimensions["A"].width = 3
    M, L, C, R = q(S["metrics"]), q(S["leads"]), q(S["campaigns"]), q(S["results"])
    rng = lambda sheet, col: f"{sheet}!{col}{FIRST}:{col}{LAST}"  # noqa: E731
    st = K.LISTS["lead_status"]
    formulas = {
        "posts": f"=SUM({rng(M, 'B')})",
        "reach": f"=SUM({rng(M, 'C')})",
        "visits": f"=SUM({rng(M, 'D')})",
        "enquiries": f"=SUM({rng(M, 'E')})",
        "leads": f"=COUNTA({rng(L, 'C')})",
        "clients": f"=SUM({rng(M, 'G')})",
        "revenue": f"=SUM({rng(M, 'H')})",
        "conv": f"=IF(SUM({rng(M, 'E')})>0,SUM({rng(M, 'G')})/SUM({rng(M, 'E')}),0)",
        "overdue": f'=COUNTIFS({rng(L, "K")},"<"&TODAY(),{rng(L, "I")},"<>{K.LISTS["won"]}",{rng(L, "I")},"<>{K.LISTS["lost"]}")',
        "pipeline": f'=SUMIFS({rng(L, "H")},{rng(L, "I")},"{st[3]}")',
        "active": f'=COUNTIF({rng(C, "L")},"{K.LISTS["campaign_status"][1]}")',
        "cpe": f"=IF(SUM({rng(R, 'F')})>0,SUM({rng(R, 'I')})/SUM({rng(R, 'F')}),0)",
    }
    fmts = {"revenue": '#,##0 "€"', "pipeline": '#,##0 "€"', "conv": "0%", "cpe": '0.00 "€"'}
    card_border = Border(left=Side(style="thick", color=VIOLET))
    for i, (label, key) in enumerate(D["kpis"]):
        row = 4 + (i // 4) * 3
        col = 2 + (i % 4) * 2
        ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + 1)
        ws.merge_cells(start_row=row + 1, start_column=col, end_row=row + 1, end_column=col + 1)
        lc = ws.cell(row=row, column=col, value=label)
        lc.font = Font(name=FONT, size=9, color="4B5563", bold=True)
        lc.fill = FORMULA_FILL
        lc.border = card_border
        vc = ws.cell(row=row + 1, column=col, value=formulas[key])
        vc.font = Font(name=FONT, size=20, bold=True, color=NAVY)
        vc.fill = FORMULA_FILL
        vc.border = card_border
        vc.alignment = Alignment(horizontal="left", indent=1)
        vc.number_format = fmts.get(key, "#,##0")
        ws.row_dimensions[row + 1].height = 30
    top = 14

    def mini_table(col, title, head, items, src_col):
        ws.cell(row=top, column=col, value=title).font = Font(name=FONT, bold=True, color=VIOLET, size=11)
        for j, h in enumerate(head):
            c = ws.cell(row=top + 1, column=col + j, value=h)
            c.font = Font(name=FONT, bold=True, color=WHITE, size=9)
            c.fill = HEAD_FILL
        for k, it in enumerate(items):
            r = top + 2 + k
            a = ws.cell(row=r, column=col, value=it)
            a.font = Font(name=FONT, size=10)
            a.border = BORDER
            letter = get_column_letter(col)
            b = ws.cell(row=r, column=col + 1, value=f"=COUNTIF({rng(L, src_col)},{letter}{r})")
            b.fill = FORMULA_FILL
            b.border = BORDER
            b.font = Font(name=FONT, size=10, bold=True)

    mini_table(2, D["by_status"], [D["status"], D["count"]], st, "I")
    mini_table(5, D["by_source"], [D["source"], D["count"]], K.LISTS["sources"], "F")
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["E"].width = 18

    metrics_ws = wb[S["metrics"]]
    chart = BarChart()
    chart.type = "col"
    chart.title = D["chart_enquiries"]
    chart.height, chart.width = 7.5, 15
    data = Reference(metrics_ws, min_col=5, min_row=HEADER_ROW, max_row=FIRST + 11)
    data2 = Reference(metrics_ws, min_col=7, min_row=HEADER_ROW, max_row=FIRST + 11)
    cats = Reference(metrics_ws, min_col=1, min_row=FIRST, max_row=FIRST + 11)
    chart.add_data(data, titles_from_data=True)
    chart.add_data(data2, titles_from_data=True)
    chart.set_categories(cats)
    chart.y_axis.majorGridlines = None
    try:
        chart.series[0].graphicalProperties.solidFill = VIOLET
        chart.series[1].graphicalProperties.solidFill = CYAN
    except Exception:  # pragma: no cover - cosmetic
        pass
    ws.add_chart(chart, "H14")

    r = top + 2 + max(len(st), len(K.LISTS["sources"])) + 2
    ws.cell(row=r, column=2, value=D["how_title"]).font = Font(name=FONT, bold=True, color=VIOLET, size=11)
    for it in D["how"]:
        r += 1
        ws.cell(row=r, column=2, value="• " + it).font = Font(name=FONT, size=10)
    return ws


def build_prompts(wb, K, only=None):
    ws = wb.create_sheet(K.SHEETS["prompts"])
    title_block(ws, "PROMPTS — NEXORA GROWTH KIT", K.START["ai_note"], 6)
    heads = ["ID", "Módulo" if K.LANG == "es" else "Module", "Título" if K.LANG == "es" else "Title",
             "Cuándo usarlo" if K.LANG == "es" else "When to use it", "Prompt",
             "Ejemplo de variables (ficticio)" if K.LANG == "es" else "Example variables (fictional)"]
    header_row(ws, heads, [7, 22, 26, 28, 90, 40])
    rows = [[p["id"], p["module"], p["title"], p["when"], p["prompt"], p["example"]]
            for p in K.PROMPTS if not only or p["id"] in only]
    write_rows(ws, rows, example=False)
    for i in range(len(rows)):
        ws.row_dimensions[FIRST + i].height = 150
        ws.cell(row=FIRST + i, column=1).font = Font(name=FONT, bold=True, color=VIOLET)
    return ws


# ---------------------------------------------------------------- workbooks
def build_full(K, path):
    wb = Workbook()
    start = wb.active
    start.title = K.SHEETS["start"]
    refs = build_lists(wb, K)
    build_calendar(wb, K, refs)
    simple_table(wb, K, "ideas", "01 · AI CONTENT STUDIO", refs,
                 validations=[("B", "pillars"), ("C", "formats"), ("D", "channels"), ("E", "priority"), ("F", "content_status")])
    simple_table(wb, K, "scripts", "01 · AI CONTENT STUDIO", refs, validations=[("H", "content_status")])
    simple_table(wb, K, "posts", "01 · AI CONTENT STUDIO", refs, example=False)
    build_campaigns(wb, K, refs)
    build_results(wb, K, refs)
    build_leads(wb, K, refs)
    simple_table(wb, K, "messages", "04 · CLIENT COMMUNICATION", refs, example=False)
    build_qa(wb, K, "icp", "05 · CUSTOMER & OFFER BUILDER", K.ICP)
    build_qa(wb, K, "offer", "05 · CUSTOMER & OFFER BUILDER", K.OFFER)
    build_metrics(wb, K, refs)
    build_dashboard(wb, K)
    build_prompts(wb, K)
    build_start(start, wb.sheetnames, K, demo=False)
    wb.move_sheet(K.SHEETS["lists"], offset=len(wb.sheetnames))
    _finish(wb, K)
    wb.save(path)


def build_demo(K, path):
    wb = Workbook()
    wb.remove(wb.active)
    start = wb.create_sheet(K.SHEETS["start"])
    refs = build_lists(wb, K)
    build_calendar(wb, K, refs, demo=True)
    build_leads(wb, K, refs, demo=True)
    build_prompts(wb, K, only=K.DEMO_PROMPT_IDS)
    build_start(start, wb.sheetnames, K, demo=True)
    wb.move_sheet(K.SHEETS["lists"], offset=len(wb.sheetnames))
    _finish(wb, K)
    wb.save(path)


def _finish(wb, K):
    wb.properties.title = "NEXORA GROWTH KIT"
    wb.properties.creator = "NEXORA AI"
    wb.properties.subject = K.UI["slogan"]
    wb.properties.language = K.LANG
    for ws in wb.worksheets:
        ws.sheet_properties.tabColor = VIOLET if ws.title[:2] in ("01", "02", "03") else CYAN
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToWidth = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToHeight = 0


# ---------------------------------------------------------------- CSV / Markdown / HTML / PDF
def export_csv(K, folder):
    os.makedirs(folder, exist_ok=True)
    for key in ["calendar", "ideas", "scripts", "posts", "campaigns", "results", "leads", "messages", "metrics"]:
        T = getattr(K, key.upper())
        rows = T.get("examples", T.get("rows"))
        headers = T["headers"]
        if key == "calendar":
            rows = [[""] + r for r in rows]
        ascii_name = unicodedata.normalize("NFKD", K.SHEETS[key]).encode("ascii", "ignore").decode()
        name = re.sub(r"[^A-Za-z0-9]+", "-", ascii_name).strip("-")
        with open(os.path.join(folder, f"{name}.csv"), "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(headers)
            w.writerows(rows)


def md_to_html(md):
    """Minimal Markdown → HTML (headings, lists, tables, quotes, bold, italics, code)."""
    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        return s

    out, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            head, body = rows[0], [r for r in rows[2:]]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table>")
            continue
        if line.startswith("> "):
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
            i += 1
            continue
        if re.match(r"^(- |\d+\. )", line):
            ordered = bool(re.match(r"^\d+\. ", line))
            tag = "ol" if ordered else "ul"
            items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i]))
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||> |- |\d+\. )", lines[i]):
            para.append(lines[i])
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


DOC_CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: Inter, Arial, sans-serif; color: #111827; font-size: 10.5pt; line-height: 1.55; }
.cover { background: #111827; color: #F8FAFC; padding: 26px 30px; border-radius: 14px; margin-bottom: 26px; }
.cover b { font-size: 24pt; letter-spacing: .04em; display: block; }
.cover span { color: #22D3EE; font-weight: 700; }
h1 { font-size: 20pt; color: #111827; border-bottom: 3px solid #6366F1; padding-bottom: 6px; }
h2 { font-size: 14pt; color: #4338ca; margin-top: 26px; page-break-after: avoid; }
h3 { font-size: 11.5pt; color: #111827; margin-top: 18px; page-break-after: avoid; }
table { width: 100%; border-collapse: collapse; margin: 10px 0 16px; font-size: 9.5pt; }
th { background: #111827; color: #fff; text-align: left; padding: 6px 8px; }
td { border-bottom: 1px solid #e2e8f0; padding: 6px 8px; vertical-align: top; }
code { background: #EEF0FF; padding: 1px 5px; border-radius: 4px; font-size: 9pt; }
blockquote { border-left: 4px solid #22D3EE; background: #F0FDFF; margin: 12px 0; padding: 8px 14px; }
.prompt { border: 1px solid #c7d2fe; border-radius: 10px; padding: 12px 14px; margin: 0 0 14px; page-break-inside: avoid; }
.prompt .meta { font-size: 8.5pt; color: #6366F1; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; }
.prompt h3 { margin: 4px 0 6px; }
.prompt .when { color: #475569; font-size: 9.5pt; margin: 0 0 8px; }
.prompt pre { white-space: pre-wrap; font-family: Consolas, Menlo, monospace; font-size: 9.5pt; background: #F8FAFC; border-radius: 8px; padding: 10px; margin: 0 0 8px; }
.prompt .ex { font-size: 9pt; color: #334155; }
footer { margin-top: 30px; font-size: 8.5pt; color: #64748b; }
"""


def html_doc(title, body, lang):
    return f"""<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{DOC_CSS}</style></head><body>
<div class="cover"><b>NEXORA <span>AI</span></b>NEXORA GROWTH KIT · v{VERSION} · Work smarter. Grow faster.</div>
{body}
<footer>© NEXORA AI · {'Uso exclusivo para tu negocio. Prohibida su redistribución.' if lang == 'es' else 'For use in your own business only. Redistribution prohibited.'}</footer>
</body></html>"""


def prompts_markdown(K):
    es = K.LANG == "es"
    lines = [f"# {'Los 20 prompts' if es else 'The 20 prompts'} — NEXORA GROWTH KIT", "",
             K.START["ai_note"], "",
             ("Sustituye todo lo que está entre [corchetes] por información real de tu negocio."
              if es else "Replace everything in [brackets] with real information about your business."), ""]
    current = None
    for p in K.PROMPTS:
        if p["module"] != current:
            current = p["module"]
            lines += [f"## {current}", ""]
        lines += [f"### {p['id']} · {p['title']}", "",
                  f"*{'Cuándo' if es else 'When'}:* {p['when']}", "",
                  "```", p["prompt"], "```", "",
                  f"*{'Ejemplo ficticio' if es else 'Fictional example'}:* {p['example']}", ""]
    return "\n".join(lines)


def prompts_html(K):
    es = K.LANG == "es"
    parts = [f"<h1>{'Los 20 prompts' if es else 'The 20 prompts'}</h1>",
             f"<blockquote>{html.escape(K.START['ai_note'])}</blockquote>"]
    current = None
    for p in K.PROMPTS:
        if p["module"] != current:
            current = p["module"]
            parts.append(f"<h2>{html.escape(current)}</h2>")
        parts.append(
            f"<div class='prompt'><div class='meta'>{p['id']} · {html.escape(p['module'])}</div>"
            f"<h3>{html.escape(p['title'])}</h3><p class='when'>{'Cuándo' if es else 'When'}: {html.escape(p['when'])}</p>"
            f"<pre>{html.escape(p['prompt'])}</pre>"
            f"<p class='ex'><strong>{'Ejemplo ficticio' if es else 'Fictional example'}:</strong> {html.escape(p['example'])}</p></div>")
    return "\n".join(parts)


def render_pdfs(pairs):
    script = os.path.join(HERE, "render_pdf.cjs")
    try:
        subprocess.run(["node", script, *[x for pair in pairs for x in pair]], check=True, cwd=HERE)
        return True
    except Exception as e:  # pragma: no cover - environment dependent
        print(f"⚠ PDF rendering skipped ({e}). HTML versions are included; print them to PDF from a browser.")
        return False


LICENSE_TXT = """NEXORA GROWTH KIT v{v} — Licence / Licencia

ES: Licencia personal, no exclusiva e intransferible para usar y modificar estos materiales en tu propio negocio.
No está permitido revender, redistribuir, compartir públicamente ni presentar los materiales como propios.
Los ejemplos incluidos son ficticios. NEXORA AI no garantiza resultados económicos.

EN: Personal, non-exclusive, non-transferable licence to use and modify these materials in your own business.
You may not resell, redistribute, publicly share or present the materials as your own.
Included examples are fictional. NEXORA AI does not guarantee financial results.

© NEXORA AI
"""


def main():
    pdf = "--no-pdf" not in sys.argv
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    kit_root = os.path.join(DIST, KIT_DIRNAME)
    os.makedirs(DEMO_DIR, exist_ok=True)
    pdf_jobs = []
    for lang in ("es", "en"):
        K = load(lang)
        L = lang.upper()
        out = os.path.join(kit_root, L)
        os.makedirs(out, exist_ok=True)
        build_full(K, os.path.join(out, f"NEXORA-Growth-Kit-{L}.xlsx"))
        build_demo(K, os.path.join(DEMO_DIR, f"nexora-growth-kit-demo-{lang}.xlsx"))
        export_csv(K, os.path.join(out, "csv"))
        with open(os.path.join(HERE, "content", f"manual_{lang}.md"), encoding="utf-8") as f:
            manual_md = f.read()
        shutil.copy(os.path.join(HERE, "content", f"manual_{lang}.md"), os.path.join(out, f"NEXORA-Manual-{L}.md"))
        man_html = os.path.join(out, f"NEXORA-Manual-{L}.html")
        with open(man_html, "w", encoding="utf-8") as f:
            f.write(html_doc("NEXORA Growth Kit — Manual", md_to_html(manual_md), lang))
        with open(os.path.join(out, f"NEXORA-Prompts-{L}.md"), "w", encoding="utf-8") as f:
            f.write(prompts_markdown(K))
        pr_html = os.path.join(out, f"NEXORA-Prompts-{L}.html")
        with open(pr_html, "w", encoding="utf-8") as f:
            f.write(html_doc("NEXORA Growth Kit — Prompts", prompts_html(K), lang))
        pdf_jobs += [(man_html, man_html[:-5] + ".pdf"), (pr_html, pr_html[:-5] + ".pdf")]
        print(f"✔ {L}: workbook, demo, CSV, manual and prompts")
    with open(os.path.join(kit_root, "LICENSE.txt"), "w", encoding="utf-8") as f:
        f.write(LICENSE_TXT.format(v=VERSION))
    with open(os.path.join(kit_root, "LEEME-README.txt"), "w", encoding="utf-8") as f:
        f.write("NEXORA GROWTH KIT v{v}\n\nES: Abre la carpeta ES y empieza por NEXORA-Manual-ES.pdf y la hoja «Inicio».\n"
                "EN: Open the EN folder and start with NEXORA-Manual-EN.pdf and the “Start” sheet.\n".format(v=VERSION))
    if pdf:
        render_pdfs(pdf_jobs)
    zip_path = os.path.join(DIST, f"{KIT_DIRNAME}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(kit_root):
            for name in sorted(files):
                full = os.path.join(base, name)
                z.write(full, os.path.relpath(full, DIST))
    print(f"✔ Product ZIP ready for upload: {os.path.relpath(zip_path, ROOT)}")
    print(f"✔ Free demos: {os.path.relpath(DEMO_DIR, ROOT)}/")


if __name__ == "__main__":
    main()
