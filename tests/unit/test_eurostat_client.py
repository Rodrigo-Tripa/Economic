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