import pytest
from unittest.mock import MagicMock

from erl.data.eurostat_client import EurostatClient
from erl.data.storage import Storage
from erl.data.pipeline import DataPipeline

DATA = {
    "dataset": "nama_10_gdp",
    "country": "PT"
}

dataset_code = "nama_10_gdp"
params = {"geo": "PT", "unit": "CP_MEUR"}

@pytest.fixture
def eurostat_client():
    client = MagicMock(spec=EurostatClient)
    client.fetch_dataset.return_value = DATA
    return client

@pytest.fixture
def storage():
    return MagicMock(spec=Storage)

def test_run_fetches_dataset_and_saves_json(eurostat_client, storage):
    pipeline = DataPipeline(eurostat_client, storage)

    result = pipeline.run(dataset_code, params)

    eurostat_client.fetch_dataset.assert_called_once_with(dataset_code, params)

    storage.save_json.assert_called_once_with("nama_10_gdp.json", DATA)

    assert result == DATA
