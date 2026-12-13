import os
import time
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, ImageEnhance

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY was not found in .env")

client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-3.1-flash-lite"
MAX_RETRIES = 5

images_dir = Path("pages_images")
checkpoints_dir = Path("ocr_pages")
output_dir = Path("extracted_text")
checkpoints_dir.mkdir(exist_ok=True)
output_dir.mkdir(exist_ok=True)

prompt = """
You are an expert OCR system.

Extract ALL visible text from this document image.

Important instructions:
- Extract both Arabic and English text.
- Do not skip any text, even if it appears small.
- Preserve the original wording exactly.
- Preserve Arabic right-to-left reading order.
- Preserve English left-to-right reading order.
- Extract tables row by row.
- Preserve course codes, numbers, dates, and headings.
- Do not summarize or translate.
- Do not describe the image.
- If some text is unclear, mark it as [unclear].
- If the page contains no text at all, return exactly: EMPTY_PAGE

Return only the extracted text.
"""


def page_number(path):
    return int(path.stem.split("_")[-1])


def combine_pages(pdf_name, folder):
    """Merge all saved pages into one text file."""
    pages = sorted(folder.glob("page_*.txt"), key=page_number)
    with open(output_dir / f"{pdf_name}.txt", "w", encoding="utf-8") as file:
        for page in pages:
            file.write(f"\n\n--- Page {page_number(page)} ---\n\n")
            file.write(page.read_text(encoding="utf-8"))
    return len(pages)


def extract_text(image_path):
    """Enhance the image, then send it to Gemini (with retries)."""
    image = Image.open(image_path).convert("RGB")
    image = ImageEnhance.Contrast(image).enhance(1.5)
    image = ImageEnhance.Sharpness(image).enhance(2.0)

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    image_part = types.Part.from_bytes(data=buffer.getvalue(), mime_type="image/png")

    for attempt in range(MAX_RETRIES):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME, contents=[prompt, image_part]
            )
            return response.text or ""
        except Exception as error:
            print(f"Attempt {attempt + 1} failed: {error}")
            if attempt == MAX_RETRIES - 1:
                raise
            wait_time = 10 * 2 ** attempt  # 10, 20, 40, 80 seconds
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)


pdf_folders = sorted(folder for folder in images_dir.iterdir() if folder.is_dir())
if not pdf_folders:
    raise FileNotFoundError("No PDF image folders found.")

for pdf_folder in pdf_folders:
    pdf_name = pdf_folder.name
    checkpoint_folder = checkpoints_dir / pdf_name
    checkpoint_folder.mkdir(exist_ok=True)
    image_files = sorted(pdf_folder.glob("*.png"), key=page_number)

    print(f"\nProcessing: {pdf_name}")
    print(f"Total pages: {len(image_files)}")

    for image_path in image_files:
        number = page_number(image_path)
        checkpoint = checkpoint_folder / f"page_{number:04d}.txt"

        # Skip completed pages, so the script can resume
        if checkpoint.exists():
            if checkpoint.read_text(encoding="utf-8").strip():
                print(f"Skipped page {number}: already completed")
                continue
            print(f"Reprocessing empty page {number}...")

        print(f"Processing page {number}...")
        try:
            checkpoint.write_text(extract_text(image_path), encoding="utf-8")
            combine_pages(pdf_name, checkpoint_folder)
            print(f"Saved page {number}")
            time.sleep(1)
        except Exception as error:
            print("\nOCR stopped because of an error:")
            print(error)
            print("Your completed pages are saved.")
            print("Run this script again later to resume.")
            raise SystemExit(1)

    total_saved = combine_pages(pdf_name, checkpoint_folder)
    print(f"Finished {pdf_name}: {total_saved} pages saved.")

print("\nAll PDF files have been processed!")