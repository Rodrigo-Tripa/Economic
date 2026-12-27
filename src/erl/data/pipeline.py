from erl.data.eurostat_client import EurostatClient
from erl.data.storage import Storage

class DataPipeline:
    def __init__(self, eurostat_client, storage):

        self.eurostat_client = eurostat_client
        self.storage = storage

    def fetch_dataset(self, dataset_code, params):
        
        return self.eurostat_client.fetch_dataset(dataset_code, params)

    def save_json(self, dataset_code, data):

        self.storage.save_json(dataset_code + ".json", data)

    def run(self, dataset_code, params):

        data = self.fetch_dataset(dataset_code, params)
        self.save_json(dataset_code, data)

        return data