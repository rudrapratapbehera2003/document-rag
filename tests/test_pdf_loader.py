
import fitz
import pytest

from app.ingestion.pdf_loader import PDFLoader


@pytest.fixture
def sample_pdf(tmp_path):

    pdf_path = tmp_path / "sample.pdf"

    document = fitz.open()

    page1 = document.new_page()
    page1.insert_text(
        (50, 50),
        "Python is a programming language."
    )

    page2 = document.new_page()
    page2.insert_text(
        (50, 50),
        "Python supports object-oriented programming."
    )

    document.save(pdf_path)
    document.close()

    return pdf_path


def test_load_pdf_success(sample_pdf):

    loader = PDFLoader()

    result = loader.load_pdf(sample_pdf)

    assert len(result) == 2

    assert result[0]["page_number"] == 1

    assert result[1]["page_number"] == 2

    assert "Python" in result[0]["text"]

    assert result[0]["document_name"] == "sample.pdf"


def test_file_not_found():

    loader = PDFLoader()

    with pytest.raises(FileNotFoundError):
        loader.load_pdf("missing.pdf")


def test_invalid_extension(tmp_path):

    file_path = tmp_path / "sample.txt"
    file_path.write_text("This is not a PDF.")

    loader = PDFLoader()

    with pytest.raises(ValueError):
        loader.load_pdf(file_path)
