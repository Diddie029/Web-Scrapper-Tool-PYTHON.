
import csv
from io import BytesIO, StringIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def safe_value(value):
    """Prevent spreadsheet formula injection."""
    value = str(value or "")

    if value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value

    return value


def get_export_rows(data):
    """Convert scraped information into tabular records."""

    rows = []

    for item in data.get("headings", []):
        rows.append([
            "Heading",
            item.get("tag", ""),
            item.get("text", ""),
            "",
            ""
        ])

    for item in data.get("paragraphs", []):
        rows.append([
            "Paragraph",
            "",
            item,
            "",
            ""
        ])

    for item in data.get("links", []):
        rows.append([
            "Link",
            "",
            item.get("text", ""),
            item.get("url", ""),
            ""
        ])

    for item in data.get("images", []):
        rows.append([
            "Image",
            "",
            item.get("alt", ""),
            item.get("url", ""),
            item.get("alt", "")
        ])

    return rows


def export_csv(data):

    text_stream = StringIO(newline="")

    writer = csv.writer(text_stream)

    writer.writerow([
        "Category",
        "Tag",
        "Content",
        "URL",
        "Alt Text"
    ])

    for row in get_export_rows(data):
        writer.writerow([
            safe_value(value) for value in row
        ])

    output = BytesIO(
        text_stream.getvalue().encode("utf-8-sig")
    )

    output.seek(0)

    return output


def export_excel(data):

    workbook = Workbook()

    default_sheet = workbook.active
    workbook.remove(default_sheet)

    headers = ["Content", "URL"]

    sheet_data = {
        "Headings": [
            [item.get("tag", ""), item.get("text", "")]
            for item in data.get("headings", [])
        ],
        "Paragraphs": [
            ["Paragraph", item]
            for item in data.get("paragraphs", [])
        ],
        "Links": [
            [item.get("text", ""), item.get("url", "")]
            for item in data.get("links", [])
        ],
        "Images": [
            [item.get("alt", ""), item.get("url", "")]
            for item in data.get("images", [])
        ]
    }

    for sheet_name, rows in sheet_data.items():

        sheet = workbook.create_sheet(sheet_name)

        sheet.append(headers)

        for row in rows:
            sheet.append([
                safe_value(value)
                for value in row
            ])

        for cell in sheet[1]:
            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                start_color="059669",
                end_color="059669",
                fill_type="solid"
            )

            cell.alignment = Alignment(
                horizontal="center"
            )

        sheet.column_dimensions["A"].width = 30
        sheet.column_dimensions["B"].width = 70

        sheet.freeze_panes = "A2"

    output = BytesIO()

    workbook.save(output)

    output.seek(0)

    return output
