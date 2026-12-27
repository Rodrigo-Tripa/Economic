import pytest
import json
from pathlib import Path
from erl.data.storage import Storage


def test_prepare_directory(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    storage.prepare_directory()

    assert storage.base_dir.is_dir(), "Directory was not created"


def test_prepare_directory_existing(tmp_path):

    path = tmp_path / "eurostat"
    path.mkdir()

    storage = Storage(path)

    storage.prepare_directory()

    assert storage.base_dir.is_dir(), "Existing directory should remain available"


def test_prepare_directory_nested(tmp_path):

    storage = Storage(tmp_path / "data" / "raw" / "eurostat")

    storage.prepare_directory()

    assert storage.base_dir.is_dir(), "Nested directories were not created"


def test_get_file_path(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    result = storage.get_file_path("data.json")

    assert result == storage.base_dir / "data.json", "File path is incorrect"


def test_get_file_path_invalid_type(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    with pytest.raises(TypeError):
        storage.get_file_path(123)


@pytest.mark.parametrize("filename", ["", " ", "../data.json", "folder/data.json", "folder\\data.json", ".", ".."])
def test_get_file_path_invalid_filename(tmp_path, filename):

    storage = Storage(tmp_path / "eurostat")

    with pytest.raises(ValueError):
        storage.get_file_path(filename)


def test_save_json(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    data = {"country": "Portugal", "year": 2026}

    storage.save_json("data.json", data)

    result = json.loads((storage.base_dir / "data.json").read_text(encoding="utf-8"))

    assert result == data, "Saved JSON data does not match the original data"


def test_save_json_creates_directory(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    storage.save_json("data.json", {"value": 10})

    assert storage.base_dir.is_dir(), "Storage directory was not created automatically"


def test_save_json_preserves_unicode(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    data = {"country": "Portugal", "region": "Évora"}

    storage.save_json("data.json", data)

    content = (storage.base_dir / "data.json").read_text(encoding="utf-8")

    assert "Évora" in content, "Unicode characters were not preserved"


def test_save_json_overwrites_existing_file(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    storage.save_json("data.json", {"value": 10})
    storage.save_json("data.json", {"value": 20})

    result = storage.load_json("data.json")

    assert result == {"value": 20}, "Existing JSON file was not overwritten"


def test_load_json(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    data = {"country": "Portugal", "year": 2026}

    storage.save_json("data.json", data)

    result = storage.load_json("data.json")

    assert result == data, "Loaded JSON data does not match the saved data"


def test_load_json_missing_file_raises_file_not_found_error(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    with pytest.raises(FileNotFoundError):
        storage.load_json("missing.json")


def test_list_json_files(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    storage.save_json("inflation.json", {"value": 2.4})
    storage.save_json("gdp.json", {"value": 100})

    result = storage.list_json_files()

    assert set(result) == {"inflation.json", "gdp.json"}, "JSON file list is incorrect"


def test_list_json_files_empty_directory(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    storage.prepare_directory()

    result = storage.list_json_files()

    assert result == [], "Empty directory should return an empty list"


def test_list_json_files_missing_directory(tmp_path):

    storage = Storage(tmp_path / "eurostat")

    result = storage.list_json_files()

    assert result == [], "Missing directory should return an empty list"


def test_list_json_files_ignores_other_extensions(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    storage.prepare_directory()

    (storage.base_dir / "notes.txt").write_text("Notes")
    (storage.base_dir / "data.csv").write_text("Data")
    storage.save_json("data.json", {"value": 10})

    result = storage.list_json_files()

    assert result == ["data.json"], "Non-JSON files should not be listed"


def test_list_json_files_ignores_directories(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    storage.prepare_directory()

    (storage.base_dir / "nested.json").mkdir()

    result = storage.list_json_files()

    assert result == [], "Directories should not be included in the JSON file list"


def test_delete_json(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    storage.save_json("data.json", {"value": 10})

    storage.delete_json("data.json")

    assert not (storage.base_dir / "data.json").exists(), "JSON file was not deleted"


def test_delete_json_missing_file(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    storage.prepare_directory()

    storage.delete_json("missing.json")

    assert storage.base_dir.is_dir(), "Deleting a missing file should not affect the directory"


def test_delete_json_ignores_directories(tmp_path):

    storage = Storage(tmp_path / "eurostat")
    storage.prepare_directory()

    directory = storage.base_dir / "data.json"
    directory.mkdir()

    storage.delete_json("data.json")

    assert directory.is_dir(), "delete_json should not remove directories"
