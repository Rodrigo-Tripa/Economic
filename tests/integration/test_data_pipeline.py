
import httpx
from erl.data.eurostat_client import EurostatClient
from erl.data.storage import Storage
from erl.data.pipeline import DataPipeline


DATA = {
    "dataset": "nama_10_gdp",
    "country": "PT"
}

dataset_code = "nama_10_gdp"
params = {"geo": "PT", "unit": "CP_MEUR"}


def test_data_pipeline_integration(tmp_path):

    requests = []

    def handler(request):

        requests.append(request)

        return httpx.Response(200, json=DATA)

    transport = httpx.MockTransport(handler)

    storage = Storage(tmp_path / "eurostat")

    with EurostatClient("https://example.com/statistics/", transport=transport) as eurostat_client:

        pipeline = DataPipeline(eurostat_client, storage)

        result = pipeline.run(dataset_code, params)

    assert len(requests) == 1, "Expected exactly one HTTP request"

    assert requests[0].method == "GET", "HTTP method should be GET"

    assert requests[0].url.path == "/statistics/nama_10_gdp", "Request URL is incorrect"

    assert dict(requests[0].url.params) == params, "Request parameters are incorrect"

    assert result == DATA, "Pipeline result does not match expected data"

    assert "nama_10_gdp.json" in storage.list_json_files(), "JSON file was not saved"

    saved_data = storage.load_json("nama_10_gdp.json")

    assert saved_data == DATA, "Saved JSON data does not match the original data"
