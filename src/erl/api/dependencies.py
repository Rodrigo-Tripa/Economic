from collections.abc import Iterator

from erl.api.config import EUROSTAT_BASE_URL
from erl.data.eurostat_client import EurostatClient
from erl.data.pipeline import DataPipeline
from erl.data.storage import Storage


def get_pipeline() -> Iterator[DataPipeline]:
    with EurostatClient(EUROSTAT_BASE_URL) as client:
        storage = Storage()
        pipeline = DataPipeline(client, storage)

        yield pipeline