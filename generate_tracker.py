import argparse, datetime as dt, random, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter as col

def header(ws, row, titles, widths=None):
    for i, t in enumerate(titles, 1):
        c = ws.cell(row, i, t)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1A4A8A")
        c.alignment = Alignment(horizontal="center", wrap_text=True)
    for i, w in enumerate(widths or [], 1):
        ws.column_dimensions[col(i)].width = w

def dropdown(ws, cells, values):
    rule = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True, showErrorMessage=True)
    ws.add_data_validation(rule)
    rule.add(cells)

def bar(ws, title, data_col, last_row, anchor):
    chart = BarChart()
    chart.title, chart.legend = title, None
    chart.add_data(Reference(ws, min_col=data_col, min_row=1, max_row=last_row), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=last_row))
    chart.x_axis.delete = chart.y_axis.delete = False
    ws.add_chart(chart, anchor)

CLIENTS = ["Client-A", "Client-B", "Client-C"]
CATEGORIES = ["Security Alert", "Threat Intel", "Validation Required", "Device Not Reporting", "Integration Issue", "Other"]
STATUSES = ["Open", "In Progress", "Closed"]
ROWS = 2000

def build(sample):
    wb = openpyxl.Workbook()
    log = wb.active
    log.title = "Daily Entry"
    header(log, 1, ["Date", "Category", "Client", "Description", "Severity", "Ticket ID", "Status", "Closed Date"], [12, 24, 18, 50, 12, 12, 14, 14])
    log.freeze_panes = "A2"
    end = ROWS + 1
    dropdown(log, f"B2:B{end}", CATEGORIES)
    dropdown(log, f"E2:E{end}", ["High", "Medium", "Low"])
    dropdown(log, f"G2:G{end}", STATUSES)
    if sample:
        for i in range(60):
            day = dt.date(2027, 1, 1) + dt.timedelta(days=i % 28)
            status = random.choice(STATUSES)
            log.append([day, random.choice(CATEGORIES), random.choice(CLIENTS), "Synthetic example alert", random.choice(["High", "Medium", "Low"]), 1000 + i, status, day if status == "Closed" else None])
        for r in range(2, 62):
            log.cell(r, 1).number_format = log.cell(r, 8).number_format = "dd-mmm-yy"
    for name, key, items in (("By Client", "C", CLIENTS), ("By Category", "B", CATEGORIES)):
        ws = wb.create_sheet(name)
        header(ws, 1, [name[3:], *STATUSES, "Total"], [26, 12, 14, 12, 12])
        rows = len(items) + (10 if key == "C" else 0)
        for n in range(rows):
            r = n + 2
            ws.cell(r, 1, items[n] if n < len(items) else None)
            for j, status in enumerate(STATUSES, 2):
                ws.cell(r, j, f'=IF($A{r}="","",COUNTIFS(\'Daily Entry\'!${key}$2:${key}${end},$A{r},\'Daily Entry\'!$G$2:$G${end},"{status}"))')
            ws.cell(r, 5, f'=IF($A{r}="","",SUM(B{r}:D{r}))')
        bar(ws, "Tickets " + name.lower(), 5, len(items) + 1, "G2")
    return wb

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--sample", action="store_true", help="fill with synthetic data")
    args = parser.parse_args()
    random.seed(7)
    build(args.sample).save(args.output)
    print("Saved", args.output)
