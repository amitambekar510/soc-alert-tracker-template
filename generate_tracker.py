import argparse, datetime as dt, json, random, re, zipfile
from pathlib import Path
import openpyxl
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
SEVERITIES = ["High", "Medium", "Low"]
ALLOWED = {"CLIENTS", "CATEGORIES", "STATUSES", "SEVERITIES", "ROWS"}

def build(sample):
    wb = openpyxl.Workbook()
    log = wb.active
    log.title = "Daily Entry"
    header(log, 1, ["Date", "Category", "Client", "Description", "Severity", "Ticket ID", "Status", "Closed Date"], [12, 24, 18, 50, 12, 12, 14, 14])
    log.freeze_panes = "A2"
    end = ROWS + 1
    dropdown(log, f"B2:B{end}", CATEGORIES)
    dropdown(log, f"E2:E{end}", SEVERITIES)
    dropdown(log, f"G2:G{end}", STATUSES)
    if sample:
        for i in range(60):
            day = dt.date(2027, 1, 1) + dt.timedelta(days=i % 28)
            status = random.choice(STATUSES)
            log.append([day, random.choice(CATEGORIES), random.choice(CLIENTS), "Synthetic example alert", random.choice(SEVERITIES), 1000 + i, status, day if status == STATUSES[-1] else None])
        for r in range(2, 62):
            log.cell(r, 1).number_format = log.cell(r, 8).number_format = "dd-mmm-yy"
    for name, key, items in (("By Client", "C", CLIENTS), ("By Category", "B", CATEGORIES)):
        ws = wb.create_sheet(name)
        header(ws, 1, [name[3:], *STATUSES, "Total"], [26] + [14] * (len(STATUSES) + 1))
        rows = len(items) + (10 if key == "C" else 0)
        for n in range(rows):
            r = n + 2
            ws.cell(r, 1, items[n] if n < len(items) else None)
            for j, status in enumerate(STATUSES, 2):
                ws.cell(r, j, f'=IF($A{r}="","",COUNTIFS(\'Daily Entry\'!${key}$2:${key}${end},$A{r},\'Daily Entry\'!$G$2:$G${end},"{status}"))')
            ws.cell(r, len(STATUSES) + 2, f'=IF($A{r}="","",SUM(B{r}:{col(len(STATUSES) + 1)}{r}))')
        bar(ws, "Tickets " + name.lower(), len(STATUSES) + 2, len(items) + 1, col(len(STATUSES) + 4) + "2")
    return wb

def finish(path):
    art = Path(__file__).parent / "assets" / "bg.png"
    with zipfile.ZipFile(path) as src:
        files = {n: src.read(n) for n in src.namelist()}
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    link = f'<Relationship Id="rIdBg" Type="{rel}/image" Target="../media/bg.png"/>'
    for name in [n for n in files if re.match(r"xl/worksheets/sheet\d+\.xml$", n)]:
        xml = files[name].decode()
        tag = f'<picture xmlns:r="{rel}" r:id="rIdBg"/>'
        spot = re.search(r"<(oleObjects|controls|webPublishItems|tableParts|extLst)\b|</worksheet>", xml).start()
        files[name] = (xml[:spot] + tag + xml[spot:]).encode()
        rels = name.replace("worksheets/", "worksheets/_rels/") + ".rels"
        old = files.get(rels, b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>').decode()
        files[rels] = old.replace("</Relationships>", link + "</Relationships>").encode()
    types = files["[Content_Types].xml"].decode()
    if 'Extension="png"' not in types:
        types = types.replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>')
    files["[Content_Types].xml"] = types.encode()
    files["xl/media/bg.png"] = art.read_bytes()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as out:
        for n, data in files.items():
            out.writestr(n, data)


def configure(path):
    settings = json.loads(Path(path).read_text(encoding="utf-8"))
    for key, value in settings.items():
        name = key.upper()
        if name not in ALLOWED:
            raise SystemExit(f"Unknown setting: {key}")
        if name == "MONTH":
            value = dt.date.fromisoformat(value + "-01")
        globals()[name] = value


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("--sample", action="store_true", help="fill with synthetic data")
    parser.add_argument("--config", help="JSON file with your own settings")
    args = parser.parse_args()
    if args.config:
        configure(args.config)
    random.seed(7)
    build(args.sample).save(args.output)
    finish(args.output)
    print("Saved", args.output)
