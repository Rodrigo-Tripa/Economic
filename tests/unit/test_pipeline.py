from unittest.mock import MagicMock

import pytest

from erl.data.eurostat_client import EurostatClient
from erl.data.pipeline import DataPipeline
from erl.data.storage import Storage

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


def test_fetch_dataset(eurostat_client, storage):

    pipeline = DataPipeline(eurostat_client, storage)

    result = pipeline.fetch_dataset(dataset_code, params)

    eurostat_client.fetch_dataset.assert_called_once_with(dataset_code, params)

    assert result == DATA, "Fetched dataset does not match expected data"


def test_save_json(eurostat_client, storage):

    pipeline = DataPipeline(eurostat_client, storage)

    pipeline.save_json(dataset_code, DATA)

    storage.save_json.assert_called_once_with("nama_10_gdp.json", DATA)


def test_run_does_not_save_when_fetch_fails(eurostat_client, storage):

    eurostat_client.fetch_dataset.side_effect = ValueError("Fetch failed")

    pipeline = DataPipeline(eurostat_client, storage)

    with pytest.raises(ValueError):
        pipeline.run(dataset_code, params)

    storage.save_json.assert_not_called()
