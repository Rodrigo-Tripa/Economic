import pytest
import httpx
from erl.data.eurostat_client import EurostatClient

@pytest.mark.parametrize("url", ["https://example.com", "https://example.com/", "https://example.com///"])
def test_base_url_normalization(url):
    client = EurostatClient(url)

    result = client.base_url

    assert result == "https://example.com/"

    client.close() 

@pytest.mark.parametrize("url", ["", "   "])
def test_empty_base_url_raises_value_error(url):

    with pytest.raises(ValueError):
        EurostatClient(url)

@pytest.mark.parametrize("url", [123, None, True, [], {}])
def test_invalid_base_url_type_raises_type_error(url):

    with pytest.raises(TypeError):
        EurostatClient(url)

@pytest.mark.parametrize("url", ["ftp://example.com", "file:///etc/passwd", "javascript://example.com"])
def test_base_url_rejects_invalid_scheme(url):

    with pytest.raises(ValueError):
        EurostatClient(url)

@pytest.mark.parametrize("time", ["30", None, True, []])
def test_timeout_rejects_invalid_type(time):

    with pytest.raises(TypeError):
        EurostatClient("https://example.com", time)

@pytest.mark.parametrize("time", [0, -1, -0.5])
def test_timeout_rejects_non_positive_values(time):

    with pytest.raises(ValueError):
        EurostatClient("https://example.com", time)

@pytest.mark.parametrize("time", [1, 30, 0.5, 60.5])
def test_timeout_accepts_valid_values(time):

    client = EurostatClient("https://example.com", time)

    result = client.timeout

    assert result == time

@pytest.mark.parametrize("data_code", [123, None, True, [], {}, 12.5])
def test_fetch_dataset_rejects_invalid_type(data_code):

    with pytest.raises(TypeError):
        client = EurostatClient("https://example.com")
        data = client.fetch_dataset(data_code)
        
@pytest.mark.parametrize("data_code", ["../admin", "..", "dataset/test", "dataset\\test", "dataset?format=json", "dataset#section"])
def test_fetch_dataset_rejects_invalid_value(data_code):

    with pytest.raises(ValueError):
        client = EurostatClient("https://example.com")
        data = client.fetch_dataset(data_code)

@pytest.mark.parametrize("data_code", ["", " ", "   ", "\t"])
def test_fetch_dataset_rejects_empty_code(data_code):

    with pytest.raises(ValueError):
        client = EurostatClient("https://example.com")
        data = client.fetch_dataset(data_code)

def test_fetch_dataset_returns_json():

    def handler(request):
        return httpx.Response(
            200,
            json={"dataset": "nama_10_gdp",
                  "country": "PT"
                  } 
        )

    transport = httpx.MockTransport(handler)

    eurostat_client = EurostatClient("https://example.com/", timeout=30, transport=transport)

    data = eurostat_client.fetch_dataset("nama_10_gdp", {"geo": "PT", "unit": "CP_MEUR"})

    assert data == {"dataset": "nama_10_gdp",
                    "country": "PT"
                   }

    eurostat_client.close()


def test_fetch_dataset_raises_http_status_error():

    def handler(request):
        return httpx.Response(
            404,
            json={"error": "Dataset not found"}
        )

    transport = httpx.MockTransport(handler)

    eurostat_client = EurostatClient(
        "https://example.com/",
        timeout=30,
        transport=transport
    )

    with pytest.raises(httpx.HTTPStatusError):
        eurostat_client.fetch_dataset("invalid_dataset")

    eurostat_client.close()


def test_context_manager_closes_client():

    with EurostatClient("https://example.com/") as client:
        assert not client.client.is_closed

    assert client.client.is_closed
