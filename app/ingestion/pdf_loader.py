import logging
from pathlib import Path
from typing import TypedDict

import fitz  # PyMuPDF


logger = logging.getLogger(__name__)


class PageContent(TypedDict):
    document_name: str
    page_number: int
    text: str


class PDFLoader:
    """
    Extract text and metadata from PDF documents.
    """

    def load_pdf(self, file_path: str | Path) -> list[PageContent]:

        path = Path(file_path)


        if not path.exists():
            raise FileNotFoundError(
                f"PDF file not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Provided path is not a file: {path}"
            )

        if path.suffix.lower() != ".pdf":
            raise ValueError(
                f"Unsupported file format: {path.suffix}"
            )

        extracted_pages: list[PageContent] = []

        try:
            with fitz.open(path) as pdf_document:

                if pdf_document.is_encrypted:
                    raise ValueError(
                        f"Encrypted PDF is not supported: {path.name}"
                    )

                for page_index, page in enumerate(pdf_document):

                    text = page.get_text("text").strip()

                    if not text:
                        logger.warning(
                            "No extractable text on page %s of %s",
                            page_index + 1,
                            path.name
                        )
                        continue

                    extracted_pages.append(
                        {
                            "document_name": path.name,
                            "page_number": page_index + 1,
                            "text": text
                        }
                    )

        except (FileNotFoundError, ValueError):
            raise

        except Exception as exc:
            logger.exception(
                "Failed to process PDF: %s",
                path.name
            )

            raise ValueError(
                f"Unable to process PDF: {path.name}"
            ) from exc

        if not extracted_pages:
            raise ValueError(
                f"No extractable text found in PDF: {path.name}. "
                "The document may be empty or image-based."
            )

        logger.info(
            "Successfully extracted %s pages from %s",
            len(extracted_pages),
            path.name
        )

        return extracted_pages
