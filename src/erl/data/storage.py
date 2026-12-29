import json
from pathlib import Path


class Storage:
    def __init__(self, base_dir="data/raw/eurostat"):

      self.base_dir = Path(base_dir)

    def prepare_directory(self):

       self.base_dir.mkdir(parents=True, exist_ok=True)

    def get_file_path(self, filename):

        if not isinstance(filename, str):
            raise TypeError("filename must be a string")

        filename = filename.strip()

        if not filename:
            raise ValueError("filename cannot be blank")

        if "/" in filename or "\\" in filename:
            raise ValueError("filename must be a single path segment")

        if filename in (".", ".."):
            raise ValueError("filename cannot be a relative path")

        return self.base_dir / filename

    def save_json(self, filename, data):

        self.prepare_directory()

        file_path = self.get_file_path(filename)

        with file_path.open("w", encoding="utf-8") as file:

           json.dump(data, file, indent=4, ensure_ascii=False)

    def load_json(self, filename):

        file_path = self.get_file_path(filename)

        with file_path.open("r", encoding="utf-8") as file:

           data = json.load(file)

        return data

    def list_json_files(self):

        files_list = []

        if self.base_dir.is_dir():

            files = self.base_dir.iterdir()

            for file in files:
                
                if file.is_file() and file.suffix == ".json":
                        
                    files_list.append(file.name)

        return files_list

    def delete_json(self, filename):

        file_path = self.get_file_path(filename)

        if file_path.exists() and file_path.is_file():

            file_path.unlink()
