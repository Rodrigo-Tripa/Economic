import pytest

from erl.statistics.jsonstat import transform_jsonstat


@pytest.fixture
def payload():
    return {
        "class": "dataset",
        "label": "Example",
        "source": "Eurostat",
        "updated": "2026-01-01",
        "id": ["geo", "time"],
        "size": [2, 2],
        "dimension": {
            "geo": {
                "label": "Country",
                "category": {
                    "index": {"PT": 0, "ES": 1},
                    "label": {"PT": "Portugal", "ES": "Spain"},
                },
            },
            "time": {
                "label": "Period",
                "category": {
                    "index": {"2024": 0, "2025": 1},
                    "label": {"2024": "2024", "2025": "2025"},
                },
            },
        },
        "value": {"0": 1.5, "1": 2.0, "2": None, "3": 4.0},
        "status": {"2": "Missing"},
    }


def test_transform_jsonstat_maps_coordinates(payload):
    result = transform_jsonstat(payload)

    assert result["label"] == "Example"
    assert len(result["observations"]) == 4
    assert result["observations"][0]["dimensions"] == {"geo": "PT", "time": "2024"}
    assert result["observations"][0]["geo"] == "Portugal"
    assert result["observations"][3]["value"] == 4.0
    assert result["missing_count"] == 1
    assert result["invalid_count"] == 1


def test_transform_jsonstat_supports_array_values():
    payload = {
        "id": ["geo"],
        "size": [2],
        "dimension": {
            "geo": {
                "category": {
                    "index": {"PT": 0, "ES": 1},
                    "label": {"PT": "Portugal", "ES": "Spain"},
                }
            }
        },
        "value": [10, 20],
    }

    result = transform_jsonstat(payload)

    assert [row["value"] for row in result["observations"]] == [10, 20]
