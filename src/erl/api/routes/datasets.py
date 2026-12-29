import httpx

from fastapi import APIRouter, Depends, HTTPException, Request
from typing import Annotated

from erl.api.dependencies import get_pipeline
from erl.data.pipeline import DataPipeline


router = APIRouter(
    prefix="/datasets",
    tags=["Datasets"]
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