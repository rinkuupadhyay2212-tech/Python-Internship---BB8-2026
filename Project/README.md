# Project A: PDF Search Engine

- **Student:** Upadhyay Rinku RadheShyam
- **Enrollment Number:** 2310041270
- **Project Type:** Python Web Application (Flask + SQLite + PyMuPDF / pypdf)

## Quick Start (Just Extract & Run!)
### Windows (Easiest)
1. Extract `PDF_Search_Engine-v3.zip`.
2. Open the `PDF_Search_Engine` folder and **double-click `run.bat`**.
3. Wait a few seconds — it automatically sets up a virtual environment, installs required packages, opens your browser at `http://127.0.0.1:5000`, and pre-loads the 3 sample PDFs so you can start searching immediately!

### Linux / macOS
```bash
bash run.sh
```

### Manual Run (Any OS)
```bash
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000` in your browser. Press **`Ctrl + C`** in the terminal to stop the server.

## Run Automated Tests
To verify indexing, BM25 ranking, null-value handling, and edge-case safety:
```bash
python test_app.py
```

## Folder Structure
```text
PDF_Search_Engine/
├── run.bat                 # One-click Windows launcher
├── run.sh                  # One-click Linux/macOS launcher
├── app.py                  # Main Flask web server and REST API routes
├── database.py             # SQLite database tables and helper queries
├── pdf_processor.py        # PDF text extraction, Null-Value Policy & optional OCR
├── search_engine.py        # BM25 ranking, exact-phrase search, snippets & top terms
├── test_app.py             # Automated verification test suite
├── requirements.txt        # Python dependencies
├── README.md               # Documentation & setup guide
├── templates/
│   └── index.html          # Main web interface
├── static/
│   ├── css/style.css       # Offline-ready responsive CSS + print layout
│   └── js/main.js          # Fetch API frontend logic
├── sample_pdfs/            # 3 bundled sample PDFs (auto-loaded on first launch)
└── uploads/                # Temporary folder for uploaded PDFs
```

## Null-Value Handling Policy & Scanned PDFs
- **Low (< 5% blank pages):** Kept as `Null` without inventing fake text.
- **Moderate (5%–40% blank pages):** Applies Smart Fill (`""` so search never crashes, plus metadata fallbacks) and runs OCR if Tesseract is installed.
- **High (> 50% blank pages):** Kept as `Null` and clearly flagged as a warning in the **Index Quality Scorecard**.
- **Password-Protected / Corrupted / 0-Byte Files:** Safely skipped with a plain-language status message instead of crashing.

## Theme Modes
Use the **Dark Mode / Light Mode** button in the top navigation bar to switch themes anytime. Your preference is saved automatically in your browser.
