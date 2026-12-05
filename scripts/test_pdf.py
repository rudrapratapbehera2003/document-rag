
from app.ingestion.pdf_loader import PDFLoader
from app.ingestion.text_cleaner import TextCleaner

loader = PDFLoader()
cleaner = TextCleaner()

pages = loader.load_pdf(
    "data/uploads/prompt_engineering_path.pdf"
)
# Clean extracted text
cleaned_pages = cleaner.clean_pages(pages)

# print(cleaned_pages)

for page in cleaned_pages:

    print("\nDocument:", page["document_name"])
    print("Page:", page["page_number"])
    print("Extracted text:")
    print(page["text"][:500])

    print("-" * 60)
