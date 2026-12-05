
import logging
import re
import unicodedata

from app.ingestion.pdf_loader import PageContent


logger = logging.getLogger(__name__)


class TextCleaner:
    """
    Clean extracted PDF text while preserving meaningful content.
    """

    def clean_text(self, text: str) -> str:
        """
        Clean a single piece of extracted text.

        Operations:
        1. Unicode normalization.
        2. Normalize line endings.
        3. Remove unwanted invisible characters.
        4. Normalize whitespace.
        5. Remove excessive blank lines.

        Args:
            text: Raw extracted text.

        Returns:
            Cleaned text.
        """

        if not isinstance(text, str):
            raise TypeError("Input text must be a string.")

        if not text.strip():
            return ""

        # 1. Normalize Unicode representations.
        text = unicodedata.normalize("NFC", text)

        # 2. Normalize line endings.
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # 3. Normalize common invisible whitespace characters.
        text = text.replace("\u00a0", " ")
        text = text.replace("\u200b", "")
        text = text.replace("\ufeff", "")

        # 4. Remove unwanted control characters.
        text = "".join(
            char
            for char in text
            if char in "\n\t" or unicodedata.category(char)[0] != "C"
        )

        # 5. Remove unnecessary spaces and tabs.
        text = re.sub(r"[^\S\n]+", " ", text)

        # 6. Remove spaces at the beginning and end of each line.
        lines = [
            line.strip()
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # 7. Collapse excessive blank lines.
        text = re.sub(r"\n{3,}", "\n\n", text)

        # 8. Remove leading and trailing whitespace.
        text = text.strip()

        logger.debug(
            "Text cleaning completed. Output length: %s",
            len(text)
        )

        return text

    def clean_pages(
        self,
        pages: list[PageContent]
    ) -> list[PageContent]:
        """
        Clean extracted PDF pages while preserving metadata.

        Args:
            pages: List of extracted page contents.

        Returns:
            Cleaned pages with original metadata.
        """

        cleaned_pages = []

        for page in pages:

            cleaned_text = self.clean_text(page["text"])

            # Skip pages that become empty after cleaning.
            if not cleaned_text:
                logger.warning(
                    "Skipping empty page %s from %s",
                    page["page_number"],
                    page["document_name"]
                )
                continue

            cleaned_pages.append(
                {
                    "document_name": page["document_name"],
                    "page_number": page["page_number"],
                    "text": cleaned_text
                }
            )

        logger.info(
            "Cleaned %s pages. Retained %s pages.",
            len(pages),
            len(cleaned_pages)
        )

        return cleaned_pages
