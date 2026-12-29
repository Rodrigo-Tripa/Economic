import csv
import io
import json
from typing import Annotated

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response

from erl.api.dependencies import get_pipeline
from erl.data.pipeline import DataPipeline
from erl.statistics.jsonstat import transform_jsonstat

router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
)


CATALOG = [
    {"code": "prc_hicp_midx", "name": "HICP - monthly index", "topic": "Inflation"},
    {"code": "nama_10_gdp", "name": "Gross domestic product", "topic": "National accounts"},
    {"code": "une_rt_m", "name": "Unemployment rate - monthly", "topic": "Labour market"},
    {"code": "tps00001", "name": "Population on 1 January", "topic": "Demography"},
    {"code": "teiis500", "name": "Government debt", "topic": "Public finance"},
]


@router.get("/catalog")
def get_catalog():
    return CATALOG


def fetch_eurostat(
    dataset_code: str,
    request: Request,
    pipeline: DataPipeline,
):
    params = [
        (key, value)
        for key, value in request.query_params.multi_items()
        if key != "format"
    ]
    try:
        return pipeline.run(dataset_code, params)
    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Eurostat returned HTTP {error.response.status_code}.",
        ) from error
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=503,
            detail="Unable to communicate with Eurostat.",
        ) from error
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/{dataset_code}/metadata")
def get_dataset_metadata(
    dataset_code: str,
    request: Request,
    pipeline: Annotated[DataPipeline, Depends(get_pipeline)],
):
    data = fetch_eurostat(dataset_code, request, pipeline)
    return transform_jsonstat(data)


@router.get("/{dataset_code}/export")
def export_dataset(
    dataset_code: str,
    request: Request,
    pipeline: Annotated[DataPipeline, Depends(get_pipeline)],
    format: str = Query(default="csv", pattern="^(csv|xlsx|json|json_original)$"),
):
    data = fetch_eurostat(dataset_code, request, pipeline)
    safe_code = dataset_code.replace("/", "_")

    if format in ("json", "json_original"):
        content = json.dumps(
            data if format == "json_original" else {"dataset": dataset_code, "data": transform_jsonstat(data), "original": data},
            ensure_ascii=False,
            indent=2,
        )
        return Response(
            content=content,
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{safe_code}.{format if format == "json_original" else "json"}"'},
        )

    transformed = transform_jsonstat(data)
    rows = transformed["observations"]

    if format == "csv":
        csv_output = io.StringIO(newline="")
        dimension_codes = list(transformed["dimensions"].keys())
        fieldnames = dimension_codes + ["value", "status"]
        writer = csv.DictWriter(csv_output, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            record = {code: row["dimensions"].get(code) for code in dimension_codes}
            record["value"] = row["value"]
            record["status"] = row["status"] or ""
            writer.writerow(record)
        return Response(
            content=csv_output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f'attachment; filename="{safe_code}.csv"'},
        )

    try:
        from openpyxl import Workbook
    except ImportError as error:
        raise HTTPException(status_code=503, detail="XLSX export is unavailable.") from error

    workbook = Workbook()
    sheet = workbook.active
    if sheet is None:
        raise HTTPException(status_code=500, detail="Unable to create XLSX worksheet.")
    sheet.title = "Observations"
    dimension_codes = list(transformed["dimensions"].keys())
    sheet.append(dimension_codes + ["value", "status"])
    for row in rows:
        sheet.append(
            [row["dimensions"].get(code) for code in dimension_codes]
            + [row["value"], row["status"] or ""]
        )
    xlsx_output = io.BytesIO()
    workbook.save(xlsx_output)
    return Response(
        content=xlsx_output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{safe_code}.xlsx"'},
    )


@router.get("/{dataset_code}")
def get_dataset(
    dataset_code: str,
    request: Request,
    pipeline: Annotated[DataPipeline, Depends(get_pipeline)]
):
    params = list(request.query_params.multi_items())

    try:
        data = pipeline.run(dataset_code, params)
        return data

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Eurostat returned HTTP {error.response.status_code}."
        ) from error

    except httpx.RequestError as error:
        raise HTTPException(
            status_code=503,
            detail="Unable to communicate with Eurostat."
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error