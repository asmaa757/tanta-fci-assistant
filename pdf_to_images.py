import fitz
from pathlib import Path

documents_dir = Path("documents")
output_dir = Path("pages_images")

output_dir.mkdir(exist_ok=True)

pdf_files = list(documents_dir.glob("*.pdf"))

for pdf_path in pdf_files:
    pdf_output_dir = output_dir / pdf_path.stem
    pdf_output_dir.mkdir(exist_ok=True)

    pdf_document = fitz.open(pdf_path)

    for page_number, page in enumerate(pdf_document):
        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2))

        image_path = pdf_output_dir / f"page_{page_number + 1}.png"
        pixmap.save(image_path)

    pdf_document.close()

    print(f"Converted: {pdf_path.name}")

print(f"Finished! Converted {len(pdf_files)} PDF files.")

