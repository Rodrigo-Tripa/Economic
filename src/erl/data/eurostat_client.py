from urllib.parse import urljoin, urlparse

import httpx


class EurostatClient:
    def __init__(self, base_url, timeout=30, transport=None):

        # Validate base_url
        if not isinstance(base_url, str):
            raise TypeError("base_url must be a string")

        base_url = base_url.strip()

        if not base_url:
            raise ValueError("base_url cannot be blank")

        parsed = urlparse(base_url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("base_url must use HTTP or HTTPS")

        if not parsed.netloc:
            raise ValueError(f"Invalid base_url: {base_url}")

        self.base_url = base_url.rstrip("/") + "/"

        # Validate timeout
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)):
            raise TypeError("timeout must be an integer or float")

        if timeout <= 0:
            raise ValueError("timeout must be greater than zero")


        self.timeout = timeout

        # Initialize HTTP client
        self.client = httpx.Client(timeout=self.timeout, transport=transport)

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False

    def fetch_dataset(self, dataset_code, params=None):

        # Validate dataset_code
        if not isinstance(dataset_code, str):
            raise TypeError("dataset_code must be a string")

        dataset_code = dataset_code.strip()

        if not dataset_code:
            raise ValueError("dataset_code cannot be blank")

        if "/" in dataset_code or "\\" in dataset_code:
            raise ValueError("dataset_code must be a single path segment")

        if dataset_code in (".", ".."):
            raise ValueError("dataset_code cannot be a relative path")

        if "?" in dataset_code or "#" in dataset_code:
            raise ValueError("dataset_code cannot contain query or fragment components")

        # Build request URL
        url = urljoin(self.base_url, dataset_code)

        # Send HTTP request
        response = self.client.get(
            url,
            params=params
        )

        response.raise_for_status()

        return response.json()
