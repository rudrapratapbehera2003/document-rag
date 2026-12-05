
import hashlib
import logging

from app.ingestion.pdf_loader import PageContent


logger = logging.getLogger(__name__)


class TextChunker:
    """
    Split cleaned PDF pages into smaller overlapping text chunks.
    """

    def __init__(
        self,
        chunk_size: int = 900,
        chunk_overlap: int = 150
    ):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _generate_chunk_id(
        self,
        document_name: str,
        page_number: int,
        chunk_index: int,
        text: str
    ) -> str:
        """
        Generate a deterministic ID for a chunk.
        """

        unique_content = (
            f"{document_name}|{page_number}|"
            f"{chunk_index}|{text}"
        )

        return hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

    def _find_split_position(
        self,
        text: str,
        start: int,
        end: int
    ) -> int:
        """
        Find a natural boundary near the maximum chunk size.
        """

        minimum_position = start + (self.chunk_size // 2)

        separators = [
            "\n\n",
            "\n",
            ". ",
            "? ",
            "! ",
            " "
        ]

        for separator in separators:

            position = text.rfind(
                separator,
                minimum_position,
                end
            )

            if position != -1:
                return position + len(separator)

        return end

    def _split_text(self, text: str) -> list[str]:
        """
        Split text into overlapping chunks.
        """

        if not text.strip():
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:

            end = min(
                start + self.chunk_size,
                text_length
            )

            if end < text_length:
                end = self._find_split_position(
                    text,
                    start,
                    end
                )

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            # Move backwards to preserve overlap.
            next_start = end - self.chunk_overlap

            # Avoid getting stuck or repeating the same region.
            if next_start <= start:
                next_start = end

            start = next_start

        return chunks

    def chunk_pages(
        self,
        pages: list[PageContent]
    ) -> list[dict]:
        """
        Convert cleaned pages into chunks while preserving metadata.
        """

        all_chunks = []

        for page in pages:

            page_chunks = self._split_text(
                page["text"]
            )

            for chunk_index, chunk_text in enumerate(
                page_chunks
            ):

                chunk_id = self._generate_chunk_id(
                    document_name=page["document_name"],
                    page_number=page["page_number"],
                    chunk_index=chunk_index,
                    text=chunk_text
                )

                all_chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "document_name": page["document_name"],
                        "page_number": page["page_number"],
                        "chunk_index": chunk_index,
                        "text": chunk_text
                    }
                )

        logger.info(
            "Generated %s chunks from %s pages.",
            len(all_chunks),
            len(pages)
        )

        return all_chunks
