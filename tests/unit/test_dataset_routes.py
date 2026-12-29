import io
import json

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook

from erl.api.app import app
from erl.api.dependencies import get_pipeline

JSON_STAT = {
    "label": "Unemployment rate",
    "source": "ESTAT",
    "id": ["sex", "time"],
    "size": [2, 2],
    "dimension": {
        "sex": {
            "label": "Sex",
            "category": {
                "index": {"M": 0, "F": 1},
                "label": {"M": "Males", "F": "Females"},
            },
        },
        "time": {
            "label": "Time",
            "category": {
                "index": {"2024": 0, "2025": 1},
                "label": {"2024": "2024", "2025": "2025"},
            },
        },
    },
    "value": {"0": 5.0, "1": 4.8, "2": 5.4, "3": 5.2},
}


class StubPipeline:
    def __init__(self):
        self.calls = []

    def run(self, dataset_code, params):
        self.calls.append((dataset_code, params))
        return JSON_STAT


def test_metadata_preserves_multiple_dimension_selections(monkeypatch):
    pipeline = StubPipeline()
    monkeypatch.setitem(app.dependency_overrides, get_pipeline, lambda: pipeline)

    response = TestClient(app).get(
        "/datasets/une_rt_m/metadata",
        params=[
            ("geo", "PT"),
            ("unit", "PC_ACT"),
            ("sex", "M"),
            ("sex", "F"),
            ("age", "TOTAL"),
        ],
    )

    assert response.status_code == 200
    assert pipeline.calls == [
        (
            "une_rt_m",
            [
                ("geo", "PT"),
                ("unit", "PC_ACT"),
                ("sex", "M"),
                ("sex", "F"),
                ("age", "TOTAL"),
            ],
        )
    ]
    assert len(response.json()["observations"]) == 4


@pytest.mark.parametrize("export_format", ["csv", "xlsx", "json", "json_original"])
def test_export_uses_selected_dimensions_and_excludes_format(monkeypatch, export_format):
    pipeline = StubPipeline()
    monkeypatch.setitem(app.dependency_overrides, get_pipeline, lambda: pipeline)

    response = TestClient(app).get(
        "/datasets/une_rt_m/export",
        params=[
            ("geo", "PT"),
            ("unit", "PC_ACT"),
            ("sex", "M"),
            ("sex", "F"),
            ("format", export_format),
        ],
    )

    assert response.status_code == 200
    if export_format == "csv":
        assert response.headers["content-type"].startswith("text/csv")
        assert "sex,time,value,status" in response.text
        assert "M,2024,5.0" in response.text
        assert "F,2025,5.2" in response.text
    elif export_format == "xlsx":
        worksheet = load_workbook(io.BytesIO(response.content), read_only=True).active
        assert worksheet is not None
        rows = list(worksheet.values)
        assert rows[0] == ("sex", "time", "value", "status")
        assert ("M", "2024", 5.0, None) in rows
    else:
        body = json.loads(response.content)
        if export_format == "json_original":
            assert body == JSON_STAT
        else:
            assert body["dataset"] == "une_rt_m"
            assert len(body["data"]["observations"]) == 4

    assert pipeline.calls[0][1] == [
        ("geo", "PT"),
        ("unit", "PC_ACT"),
        ("sex", "M"),
        ("sex", "F"),
    ]
