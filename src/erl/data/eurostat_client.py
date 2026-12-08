import httpx

class EurostatClient:
    def __init__(self, base_url, timeout=30):

        self.base_url = base_url
        self.timeout = timeout
        self.client = httpx.Client(timeout=self.timeout)

    def close(self):
        self.client.close()

    def __enter__(self):
        return self
    def __exit__(self, exc_type, exc_value, traceback):
        self.client.close()
        return False

    def fetch_dataset(self, dataset_code, params=None):
        url = self.base_url + dataset_code

        response = self.client.get(
            url,
            params=params
        )

        response.raise_for_status()

        return response.json()
