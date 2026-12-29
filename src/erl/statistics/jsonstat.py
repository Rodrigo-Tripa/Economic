from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def dimension_metadata(payload: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    dimensions = payload.get("dimension")
    if not isinstance(dimensions, Mapping):
        return {}

    result: dict[str, dict[str, Any]] = {}
    for code, dimension in dimensions.items():
        if not isinstance(dimension, Mapping):
            continue
        category = dimension.get("category")
        category = category if isinstance(category, Mapping) else {}
        index = category.get("index")
        index = index if isinstance(index, Mapping) else {}
        labels = category.get("label")
        labels = labels if isinstance(labels, Mapping) else {}

        if not index:
            index = {key: position for position, key in enumerate(labels)}

        categories = [
            {
                "code": category_code,
                "label": str(labels.get(category_code, category_code)),
                "index": int(category_index),
            }
            for category_code, category_index in sorted(
                index.items(), key=lambda item: int(item[1])
            )
        ]
        result[str(code)] = {
            "code": str(code),
            "label": str(dimension.get("label", code)),
            "categories": categories,
        }
    return result


def transform_jsonstat(payload: Mapping[str, Any]) -> dict[str, Any]:
    dimension_ids = payload.get("id")
    sizes = payload.get("size")
    values = payload.get("value")

    if not isinstance(dimension_ids, list) or not isinstance(sizes, list):
        raise TypeError("Invalid JSON-stat payload: id and size are required")

    if isinstance(values, Mapping):
        value_lookup = values
    elif isinstance(values, list):
        value_lookup = {str(index): value for index, value in enumerate(values)}
    else:
        value_lookup = {}

    dimensions = dimension_metadata(payload)
    codes_by_dimension: dict[str, list[str]] = {}
    for dimension_code in dimension_ids:
        metadata = dimensions.get(str(dimension_code), {})
        categories = metadata.get("categories", [])
        codes = [str(category["code"]) for category in categories]
        if not codes:
            category = payload.get("dimension", {}).get(dimension_code, {}).get("category", {})
            codes = list(category.get("label", {}).keys())
        codes_by_dimension[str(dimension_code)] = codes

    strides: list[int] = []
    stride = 1
    for size in reversed(sizes):
        strides.insert(0, stride)
        stride *= int(size)

    status = payload.get("status")
    if isinstance(status, Mapping):
        status_lookup = status
    elif isinstance(status, list):
        status_lookup = {str(index): value for index, value in enumerate(status)}
    else:
        status_lookup = {}

    observations: list[dict[str, Any]] = []
    total = stride
    for flat_index in range(total):
        remaining = flat_index
        coordinates: dict[str, str] = {}
        for position, (dimension_code, size) in enumerate(zip(dimension_ids, sizes)):
            dimension_stride = strides[position]
            category_position = remaining // dimension_stride
            remaining %= dimension_stride
            codes = codes_by_dimension.get(str(dimension_code), [])
            code = codes[category_position] if category_position < len(codes) else str(category_position)
            coordinates[str(dimension_code)] = code

        raw_key = str(flat_index)
        raw_value = value_lookup.get(raw_key)
        observation_status = status_lookup.get(raw_key)
        value = None if raw_value is None else raw_value
        row: dict[str, Any] = {
            "dimensions": coordinates,
            "value": value,
            "status": observation_status,
        }
        for dimension_code, code in coordinates.items():
            metadata = dimensions.get(dimension_code, {})
            labels = {item["code"]: item["label"] for item in metadata.get("categories", [])}
            row[dimension_code] = labels.get(code, code)
        observations.append(row)

    return {
        "label": payload.get("label"),
        "source": payload.get("source"),
        "updated": payload.get("updated"),
        "dimensions": dimensions,
        "observations": observations,
        "invalid_count": sum(row["status"] is not None for row in observations),
        "missing_count": sum(row["value"] is None for row in observations),
    }
