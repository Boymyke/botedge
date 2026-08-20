import pytest
from services.file_processor import extract_text


def test_txt_extraction(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Hello World RAG Info", encoding="utf-8")
    extracted = extract_text(str(txt_file), ".txt")
    assert "Hello World RAG Info" in extracted


def test_invalid_extension():
    with pytest.raises(ValueError):
        extract_text("somefile.xyz", ".xyz")
