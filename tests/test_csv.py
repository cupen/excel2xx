import csv
import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from excel2xx import Excel, export, main


EXAMPLE = Path(__file__).resolve().parents[1] / "example" / "test.xlsx"


def test_csv_cli_exports_field_names_and_data(tmp_path):
    output = tmp_path / "data.csv"
    assert main.main_docopt(["csv", str(EXAMPLE), "-o", str(output)]) == 0
    with output.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == list(Excel(str(EXAMPLE))[0].fields())
        rows = list(reader)
    assert json.loads(rows[0]["fieldJson"]) == {"a": 1, "b": 2}


def test_csv_preserves_quoted_text_and_arrays(tmp_path):
    output = tmp_path / "data.csv"
    row = {"name": '小明, "队长"\n第二行', "items": [1, 2]}
    sheet = Mock()
    sheet.fields.return_value = dict.fromkeys(row)
    sheet.__iter__ = Mock(return_value=iter([row]))
    export.toCSV([sheet], output)
    with output.open(encoding="utf-8", newline="") as stream:
        actual = next(csv.DictReader(stream))
    assert actual["name"] == row["name"]
    assert json.loads(actual["items"]) == row["items"]


def test_multiple_sheets_require_a_choice(tmp_path):
    output = tmp_path / "data.csv"
    with pytest.raises(ValueError, match="sheet"):
        export.toCSV([Mock(), Mock()], output)
    assert not output.exists()


def test_csv_cli_selects_a_sheet(tmp_path):
    output = tmp_path / "data.csv"
    assert main.main_docopt(["csv", str(EXAMPLE), "--sheet=Sheet1", "-o", str(output)]) == 0
    assert output.read_text(encoding="utf-8").startswith("id,desc,atk,")
