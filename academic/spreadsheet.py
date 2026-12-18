"""Bounded .xlsx reader. Neither formulas nor external relationships are evaluated."""

import io
import zipfile
import os

os.environ["OPENPYXL_DEFUSEDXML"] = "True"
os.environ["OPENPYXL_LXML"] = "False"
from openpyxl import load_workbook


def parse(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        items = archive.infolist()
        if len(items) > 100 or sum(i.file_size for i in items) > 4_000_000:
            raise ValueError("spreadsheet too large")
        if any(
            i.filename.endswith(".bin") or "externalLinks" in i.filename for i in items
        ):
            raise ValueError("unsupported workbook")
    book = load_workbook(
        io.BytesIO(data), read_only=True, data_only=False, keep_links=False
    )
    try:
        if len(book.worksheets) != 1:
            raise ValueError("one sheet required")
        sheet = book.worksheets[0]
        sheet.reset_dimensions()
        result = []
        for i, row in enumerate(sheet.iter_rows()):
            if i > 200 or len(row) != 3 or any(c.data_type in ("f", "e") for c in row):
                raise ValueError("bad row")
            values = [c.value for c in row]
            if i == 0:
                if values != ["login", "name", "unit"]:
                    raise ValueError("bad headers")
            else:
                result.append(dict(zip(("login", "name", "unit"), values)))
        if not result:
            raise ValueError("empty")
        return result
    finally:
        book.close()
