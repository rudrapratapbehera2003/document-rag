
import pytest

from app.ingestion.text_cleaner import TextCleaner


@pytest.fixture
def cleaner():
    return TextCleaner()


def test_remove_extra_spaces(cleaner):

    text = "Python     is    a programming language."

    result = cleaner.clean_text(text)

    assert result == "Python is a programming language."


def test_normalize_line_breaks(cleaner):

    text = "Python\r\nis a programming language."

    result = cleaner.clean_text(text)

    assert result == "Python\nis a programming language."


def test_remove_excessive_blank_lines(cleaner):

    text = "Python is easy.\n\n\n\nJava is powerful."

    result = cleaner.clean_text(text)

    assert result == "Python is easy.\n\nJava is powerful."


def test_preserve_special_characters(cleaner):

    text = "C++ supports OOP. Python uses @decorators."

    result = cleaner.clean_text(text)

    assert result == text


def test_empty_text(cleaner):

    result = cleaner.clean_text("   ")

    assert result == ""


def test_non_string_input(cleaner):

    with pytest.raises(TypeError):
        cleaner.clean_text(123)


def test_clean_pages_preserves_metadata(cleaner):

    pages = [
        {
            "document_name": "python.pdf",
            "page_number": 1,
            "text": "Python     is a language."
        }
    ]

    result = cleaner.clean_pages(pages)

    assert len(result) == 1
    assert result[0]["document_name"] == "python.pdf"
    assert result[0]["page_number"] == 1
    assert result[0]["text"] == "Python is a language."
