"""Compare the saved Excel formula results with the standalone NumPy analysis."""

import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np

from analysis import INPUT, LATEST, ROOT, analyze

DEFAULT_FILE = ROOT / "reports" / "Employee_Survey.xlsx"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def workbook_cells(path):
    """Read cached formula results without opening Excel or recalculating them."""
    sheets = {}
    with zipfile.ZipFile(path) as source:
        strings = ET.fromstring(source.read("xl/sharedStrings.xml"))
        labels = ["".join(t.text or "" for t in node.iter(NS + "t")) for node in strings]
        book = ET.fromstring(source.read("xl/workbook.xml"))
        relationships = ET.fromstring(source.read("xl/_rels/workbook.xml.rels"))
        targets = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}

        for sheet in book.iter(NS + "sheet"):
            rel_id = sheet.attrib[
                "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
            ]
            target = targets[rel_id]
            sheet_path = target.lstrip("/") if target.startswith("/") else "xl/" + target
            cells = {}
            document = ET.fromstring(source.read(sheet_path))
            for cell in document.iter(NS + "c"):
                address = cell.attrib["r"]
                value = cell.findtext(NS + "v")
                kind = cell.get("t", "n")
                if kind == "s":
                    value = labels[int(value)]
                elif kind == "inlineStr":
                    value = "".join(t.text or "" for t in cell.iter(NS + "t"))
                elif kind == "n" and value:
                    value = float(value)
                elif kind == "e":
                    raise ValueError(f"Excel error in {sheet.get('name')}!{address}: {value}")
                cells[address] = value
            sheets[sheet.attrib["name"]] = cells
    return sheets


def verify(path=DEFAULT_FILE):
    sheets = workbook_cells(path)
    raw = sheets["Raw Data"]
    overview = sheets["Analysis"]
    model = sheets["Regression"]
    source = json.loads(INPUT.read_text(encoding="utf-8"))
    columns = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ["A" + c for c in "ABCDEFGHIJKLMNOP"]
    rows = [
        [Path(wave["name"]).stem, number, *row]
        for wave in source
        for number, row in enumerate(wave["rows"], start=2)
    ]
    expected = {(row[0], row[1]): row[2:] for row in rows}
    actual = {
        (raw[f"A{i}"], raw[f"B{i}"]): [raw[f"{col}{i}"] for col in columns[2:]]
        for i in range(2, len(rows) + 2)
    }
    if actual != expected:
        raise ValueError("Raw Data differs from the source records.")
    for n, title in enumerate(source[0]["fields"][1:], 2):
        if sheets["Item Guide"][f"D{n}"] != title:
            raise ValueError(f"Unexpected question text in Item Guide row {n}.")

    waves, contrasts, estimates, r_squared = analyze()
    for row, wave in enumerate(waves, 8):
        keys = [
            "responses",
            "support_n",
            "recommend_n",
            "support_rate",
            "recommend_rate",
            "both_n",
        ]
        np.testing.assert_allclose(
            [overview[c + str(row)] for c in "CDEFGH"], [wave[k] for k in keys]
        )

    selected = overview["B17"]
    cohort = next(w for w in waves if w["wave"] == selected)
    np.testing.assert_equal(
        [overview["C17"], overview["E17"], overview["G17"]],
        [cohort["both_n"], cohort["support_only_n"], cohort["support_n"]],
    )
    selected_groups = [case for case in contrasts if case["wave"] == selected]
    for row, group in enumerate(selected_groups, 20):
        keys = ["q17_4_5_agree_n", "q17_1_3_agree_n", "q17_4_5_rate", "q17_1_3_rate", "gap_pp"]
        np.testing.assert_equal(overview[f"C{row}"], group["question"])
        np.testing.assert_allclose(
            [overview[c + str(row)] for c in "DEFGH"], [group[k] for k in keys]
        )

    np.testing.assert_equal(model["C7"], LATEST)
    np.testing.assert_equal(model["E7"], waves[-1]["responses"])
    np.testing.assert_allclose(model["G7"], r_squared, atol=1e-8)
    for row, estimate in enumerate(estimates, 11):
        np.testing.assert_equal(model[f"C{row}"], estimate["question"])
        keys = ["coefficient", "standard_error", "pearson_r", "item_mean"]
        for col, key in zip("DEFG", keys):
            if estimate[key] is not None:
                np.testing.assert_allclose(model[f"{col}{row}"], estimate[key], atol=1e-8)

    print(
        f"Verified {len(rows)} rows, 39 items, 4 waves, {selected} comparisons and the {LATEST} model."
    )
    return sheets


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FILE)
