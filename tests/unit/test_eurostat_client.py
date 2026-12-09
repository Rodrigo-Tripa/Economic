import pytest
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
        client = EurostatClient(url)

@pytest.mark.parametrize("url", [123, None, True, [], {}])
def test_invalid_base_url_type_raises_type_error(url):

    with pytest.raises(TypeError):
        EurostatClient(url)