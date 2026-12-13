# Tanta FCI Assistant 🎓

A RAG assistant that answers questions about the Faculty of Computers and Informatics, Tanta University, using **only** the faculty's official documents.

If the answer is not in the documents, it says so instead of making one up.

## Use Case

- **Problem:** the faculty regulations are long, so finding a specific rule (attendance, credit hours, grading...) is hard.
- **Users:** students and staff of the faculty.

## Features

- Answers questions in Arabic or English.
- Shows the source document and page number of each answer (the notebook also shows similarity and a text snippet).
- Simple chat interface built with Streamlit.

## Documents

| Text file (`extracted_text/`) | PDF (`documents/`) | Content |
|---|---|---|
| `file1.txt` | `file1.pdf` | Faculty internal regulations |
| `file2.txt` | `file2.pdf` | Student guide |
| `file3.txt` | `file3.pdf` | Data Analysis and AI program regulations |

## Technologies

- **Language:** Python
- **Embeddings:** `gemini-embedding-001`
- **Answer generation:** `gemini-3.5-flash-lite`
- **Vector database:** ChromaDB (cosine similarity)
- **Interface:** Streamlit
- **Other:** PyMuPDF, python-dotenv, Jupyter Notebook

## Project Structure

```text
tanta_fci_assistant/
├── documents/                   # Original PDFs
├── extracted_text/              # Text of each PDF
├── pages_images/                # Page images (not uploaded)
├── ocr_pages/                   # OCR result per page (not uploaded)
├── chroma_db/                   # Vector database (not uploaded)
├── Tanta_FCI_Assistant.ipynb    # RAG pipeline
├── app.py                       # Chat interface
├── logo.png                     # Faculty logo
├── pdf_to_images.py             # Text extraction: step 1
├── ocr_extraction.py            # Text extraction: step 2
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Setup

Requires Python 3.10 or newer (developed with Python 3.14).

**1. Clone the project**

```bash
git clone <https://github.com/asmaa757/tanta-fci-assistant.git>
cd tanta_fci_assistant
```

**2. Create and activate a virtual environment**

```bash
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux
```

**3. Install the libraries**

```bash
pip install -r requirements.txt
```

**4. Add your API key**

Copy `.env.example` to `.env` and add your key from [Google AI Studio](https://aistudio.google.com/):

```env
GOOGLE_API_KEY=your_google_api_key
```

Never share or upload your `.env` file.

**5. Build the database**

Run `jupyter notebook`, open `Tanta_FCI_Assistant.ipynb` and click **Run All**.

The first run takes a few minutes to create `chroma_db/`. Later runs skip stored chunks. If the free API limit is reached, the notebook waits and retries.

**6. Start the app**

```bash
streamlit run app.py
```

## How It Works

1. Load the text files and split them into pages.
2. Clean the text and split it into chunks (1000 characters, 150 overlap).
3. Convert the chunks into embeddings and store them in ChromaDB.
4. Convert the user's question into an embedding with the same model.
5. Retrieve the 5 most similar chunks.
6. Gemini writes an answer from these chunks only, with its sources.

## Adding a Document (optional)

The text is already extracted, so you don't need this to run the project. OCR was used because the Arabic text inside two of the PDFs is corrupted.

To add or replace a document:

1. Run `pdf_to_images.py` (PDF pages to images).
2. Run `ocr_extraction.py` (images to text).
3. Run `retry_empty_pages.py` (retry empty pages).
4. Run the notebook again.

## Testing

Tested in the notebook (Section 11):

| Type | Question | Expected answer | Result |
|---|---|---|---|
| Answerable | What are the departments of the faculty? | Computer Science, Information Systems, Information Technology, Software Engineering | Passed |
| Paraphrased | Which academic specializations can students study? | The same four departments | Passed |
| Specific detail | How many credit hours are needed for the Bachelor's degree? | 138 credit hours | Passed |
| Specific detail | ما هي نسبة الحضور المطلوبة لدخول الامتحان النهائي؟ | At least 75% | Passed |
| Unanswerable | What is the daily cafeteria menu? | "I couldn't find this information in the available documents." | Passed |

## Limitations

- Answers are limited to the three documents, which may not be up to date.
- The documents belong to different regulations, so always check the source.
- OCR errors can affect accuracy.
- Retrieval is a simple similarity search (no re-ranking).
- The Gemini API has usage limits.

## Future Improvements

- Add more documents.
- Improve OCR accuracy.
- Add chat memory for follow-up questions.
- Support more document formats.

## Author

Developed as a RAG assistant project for Tanta University.
