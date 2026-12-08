"""
====================================================================
CHAPTER 4: app.py — Main Flask Web Application & REST API
====================================================================
Project : Project A - PDF Search Engine
Student : Upadhyay Rinku RadheShyam (Enrollment: 2310041270)

How to run this project (Easy Way):
    - Windows : Just double-click `run.bat`!
    - Mac/Linux: Run `bash run.sh` in terminal.

Manual Run:
    1. pip install -r requirements.txt
    2. python app.py
    3. Open http://127.0.0.1:5000 in your browser.
    4. Press Ctrl + C in terminal to stop the server.

Security & Safety Rules:
    - Runs strictly on localhost (127.0.0.1) so your local PDFs stay private.
    - Enforces a safe upload limit (25 MB per request) and checks file extensions.
    - Never modifies or overwrites your original PDFs (strictly read-only).
====================================================================
"""

import csv
import io
import json
from pathlib import Path
from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_file,
    Response,
)
from werkzeug.utils import secure_filename

# Import our own helper modules
import database as db
import pdf_processor as processor
import search_engine as engine

# Initialize Flask app
app = Flask(__name__)

# Folder paths (using pathlib so it works on Windows, macOS, and Linux)
BASE_DIR = Path(__file__).parent.resolve()
UPLOAD_FOLDER = BASE_DIR / "uploads"
SAMPLE_FOLDER = BASE_DIR / "sample_pdfs"

# Make sure the uploads folder exists
UPLOAD_FOLDER.mkdir(exist_ok=True)

# Upload size cap: 25 MB max per upload request (Session Isolation & Safety)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024


def resolve_doc_path(stored_path):
    """
    Turns a stored filepath back into a real Path on disk.
    If the path was saved relative to the project folder (like
    `sample_pdfs/01_Python_Study_Notes.pdf`), it resolves cleanly even
    if you move the folder to another drive or PC!
    """
    p = Path(stored_path)
    if p.is_absolute():
        return p
    return (BASE_DIR / p).resolve()


def make_portable_path(full_path):
    """
    If a file lives inside our project folder, store its relative path
    so the database stays portable. External folders keep their full path.
    """
    resolved = Path(full_path).resolve()
    try:
        return str(resolved.relative_to(BASE_DIR))
    except ValueError:
        return str(resolved)


def bootstrap_samples_if_empty():
    """
    Runs once when the server starts:
    If the database has 0 documents, automatically indexes the 3 bundled
    sample PDFs so the web app opens ready to search right away!
    """
    db.init_db()
    if len(db.get_all_documents()) == 0 and SAMPLE_FOLDER.exists():
        for pdf_path in sorted(SAMPLE_FOLDER.glob("*.pdf")):
            doc_info, pages_list, logs = processor.process_pdf(pdf_path, null_policy="auto")
            doc_info["filepath"] = make_portable_path(pdf_path)
            db.save_document_and_pages(doc_info, pages_list, logs)


# Initialize SQLite tables and load sample PDFs on first run
bootstrap_samples_if_empty()


# ------------------------------------------------------------------
# ROUTE 1: Home Page
# ------------------------------------------------------------------
@app.route("/")
def home():
    """Renders the main PDF Search Engine web interface."""
    return render_template("index.html")


# ------------------------------------------------------------------
# ROUTE 2: Upload One or Multiple PDFs
# ------------------------------------------------------------------
@app.route("/api/upload", methods=["POST"])
def upload_pdfs():
    """
    Accepts one or more PDF files from the drag-and-drop zone, saves them
    into `uploads/`, extracts text page-by-page, and indexes them in SQLite.
    """
    files = request.files.getlist("files")
    null_policy = request.form.get("null_policy", "auto")

    if not files or all(f.filename == "" for f in files):
        return jsonify({"error": "No files selected. Please choose at least one PDF."}), 400

    summary = []
    for file in files:
        if not file.filename:
            continue

        # Clean the filename so nobody can inject weird folder paths (like ../../)
        safe_name = secure_filename(file.filename)
        if not safe_name.lower().endswith(".pdf"):
            summary.append({
                "filename": file.filename,
                "status": "Error",
                "message": "Skipped: Only .pdf files are supported.",
            })
            continue

        save_path = UPLOAD_FOLDER / safe_name
        file.save(str(save_path))

        # Process the PDF using our pdf_processor module
        doc_info, pages_list, logs = processor.process_pdf(save_path, null_policy=null_policy)
        doc_info["filepath"] = make_portable_path(save_path)
        doc_id = db.save_document_and_pages(doc_info, pages_list, logs)

        summary.append({
            "doc_id": doc_id,
            "filename": doc_info["filename"],
            "status": doc_info["status"],
            "message": doc_info["status_message"],
            "total_pages": doc_info["total_pages"],
        })

    return jsonify({"message": "Upload and indexing complete.", "results": summary})


# ------------------------------------------------------------------
# ROUTE 3: Index a Local Folder (or Load Built-in Sample PDFs)
# ------------------------------------------------------------------
@app.route("/api/index-folder", methods=["POST"])
def index_folder():
    """
    Indexes all PDF files inside a chosen folder path (non-recursive so
    files outside the selected collection are never touched).
    If `use_samples` is True, it loads the bundled `sample_pdfs/` folder!
    """
    data = request.get_json(silent=True) or {}
    use_samples = data.get("use_samples", False)
    null_policy = data.get("null_policy", "auto")

    if use_samples:
        target_folder = SAMPLE_FOLDER
    else:
        folder_str = (data.get("folder_path") or "").strip()
        if not folder_str:
            return jsonify({"error": "Please enter a valid folder path."}), 400
        target_folder = Path(folder_str)

    if not target_folder.exists() or not target_folder.is_dir():
        return jsonify({"error": f"Folder not found: {target_folder}"}), 404

    # Find only .pdf files directly inside the selected folder
    pdf_files = sorted(target_folder.glob("*.pdf"))
    if not pdf_files:
        return jsonify({"error": "No PDF files found in the selected folder."}), 404

    indexed_list = []
    for pdf_path in pdf_files:
        doc_info, pages_list, logs = processor.process_pdf(pdf_path, null_policy=null_policy)
        doc_info["filepath"] = make_portable_path(pdf_path)
        doc_id = db.save_document_and_pages(doc_info, pages_list, logs)
        indexed_list.append({
            "doc_id": doc_id,
            "filename": doc_info["filename"],
            "status": doc_info["status"],
            "message": doc_info["status_message"],
        })

    return jsonify({
        "message": f"Indexed {len(indexed_list)} PDF file(s) from '{target_folder.name}'.",
        "results": indexed_list,
    })


# ------------------------------------------------------------------
# ROUTE 4: Re-Index Existing Documents (e.g. after changing Null Policy)
# ------------------------------------------------------------------
@app.route("/api/reindex", methods=["POST"])
def reindex_all():
    """
    Refreshes all currently indexed PDFs using the selected Null Policy.
    Because `save_document_and_pages` replaces old rows, no duplicates occur.
    """
    data = request.get_json(silent=True) or {}
    null_policy = data.get("null_policy", "auto")

    docs = db.get_all_documents()
    if not docs:
        return jsonify({"message": "No documents to re-index.", "count": 0})

    updated = 0
    for d in docs:
        real_path = resolve_doc_path(d["filepath"])
        doc_info, pages_list, logs = processor.process_pdf(real_path, null_policy=null_policy)
        doc_info["filepath"] = d["filepath"]
        db.save_document_and_pages(doc_info, pages_list, logs)
        updated += 1

    return jsonify({"message": f"Re-indexed {updated} document(s) using '{null_policy}' policy."})


# ------------------------------------------------------------------
# ROUTE 5: Corpus Overview, Quality Scorecard & Top Terms
# ------------------------------------------------------------------
@app.route("/api/overview", methods=["GET"])
def get_overview():
    """
    Returns everything needed for the dashboard:
      - List of all documents (for the Index Quality Scorecard & filter list)
      - Totals (files, pages, extracted characters, null pages)
      - Top Terms & Frequency View (also used as Related Keyword Prompts)
      - Live Null & Fallback Log
    """
    docs = db.get_all_documents()
    pages = db.get_all_searchable_pages()
    logs = db.get_fallback_logs(limit=25)

    total_files = len(docs)
    total_pages = sum(d["total_pages"] for d in docs)
    total_null_pages = sum(d["null_pages"] for d in docs)
    total_chars = sum(p["char_count"] for p in pages)
    avg_quality = round(
        sum(d["quality_score"] for d in docs) / total_files, 1
    ) if total_files > 0 else 0.0

    top_terms = engine.get_top_terms(pages, top_n=12)

    return jsonify({
        "documents": docs,
        "stats": {
            "total_files": total_files,
            "total_pages": total_pages,
            "total_null_pages": total_null_pages,
            "total_chars": total_chars,
            "avg_quality": avg_quality,
            "ocr_available": processor.HAS_OCR,
        },
        "top_terms": top_terms,
        "logs": logs,
    })


# ------------------------------------------------------------------
# ROUTE 6: Search Across Indexed PDFs
# ------------------------------------------------------------------
@app.route("/api/search", methods=["POST"])
def run_search():
    """
    Runs a ranked BM25 or Exact Phrase search with optional filters:
      - query     : search words or phrase
      - mode      : 'bm25' or 'exact'
      - doc_ids   : list of selected document IDs (empty = all)
      - min_page  : optional starting page number
      - max_page  : optional ending page number
      - min_score : optional minimum relevance score
    """
    data = request.get_json(silent=True) or {}
    query = (data.get("query") or "").strip()
    mode = data.get("mode", "bm25")
    doc_ids = data.get("doc_ids") or None

    def to_int(val):
        try:
            return int(val) if val not in (None, "") else None
        except ValueError:
            return None

    def to_float(val):
        try:
            return float(val) if val not in (None, "") else 0.0
        except ValueError:
            return 0.0

    min_page = to_int(data.get("min_page"))
    max_page = to_int(data.get("max_page"))
    min_score = to_float(data.get("min_score"))

    scoped_pages = db.get_all_searchable_pages(
        doc_ids=doc_ids, min_page=min_page, max_page=max_page
    )

    results = engine.search_pages(scoped_pages, query, mode=mode, min_score=min_score)

    total_pool_pages = len(scoped_pages)
    matched_pages = len(results)
    coverage_pct = round((matched_pages / total_pool_pages) * 100, 1) if total_pool_pages > 0 else 0.0

    digest = engine.build_extractive_digest(results, max_bullets=3)

    return jsonify({
        "query": query,
        "mode": mode,
        "results": results,
        "coverage": {
            "matched_pages": matched_pages,
            "total_pool_pages": total_pool_pages,
            "coverage_pct": coverage_pct,
        },
        "digest": digest,
    })


# ------------------------------------------------------------------
# ROUTE 7: Open a PDF File in Browser (at matching page via #page=N)
# ------------------------------------------------------------------
@app.route("/pdf/<int:doc_id>", methods=["GET"])
def serve_pdf(doc_id):
    """
    Sends the original PDF file (read-only) to the browser.
    The frontend links to `/pdf/1#page=3` so the browser jumps straight
    to Page 3! If the file was moved or deleted, returns a clear message.
    """
    doc = db.get_document_by_id(doc_id)
    if not doc:
        return "<h3>Document not found in the index.</h3>", 404

    file_path = resolve_doc_path(doc["filepath"])
    if not file_path.exists():
        return (
            f"<h3>Missing File</h3>"
            f"<p>The file <b>{doc['filename']}</b> is no longer available at its saved path.</p>"
            f"<p>Please re-upload it or remove it from the index.</p>"
        ), 404

    return send_file(str(file_path), mimetype="application/pdf")


# ------------------------------------------------------------------
# ROUTE 8: Export Search Results as CSV or JSON
# ------------------------------------------------------------------
@app.route("/api/export", methods=["POST"])
def export_results():
    """Exports the current search results as a downloadable CSV or JSON file."""
    data = request.get_json(silent=True) or {}
    fmt = data.get("format", "csv").lower()
    results = data.get("results", [])
    query = data.get("query", "search")

    if fmt == "json":
        payload = json.dumps({"query": query, "results": results}, indent=2)
        return Response(
            payload,
            mimetype="application/json",
            headers={"Content-Disposition": "attachment; filename=pdf_search_results.json"},
        )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Document", "Page Number", "Relevance Score", "Hits", "Snippet"])
    for r in results:
        writer.writerow([
            r.get("filename", ""),
            r.get("page_number", ""),
            r.get("score", ""),
            r.get("hit_count", ""),
            r.get("raw_snippet", ""),
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=pdf_search_results.csv"},
    )


# ------------------------------------------------------------------
# ROUTE 9: Delete One Document or Reset Entire Session
# ------------------------------------------------------------------
@app.route("/api/document/<int:doc_id>", methods=["DELETE"])
def remove_document(doc_id):
    """Removes a single document from the SQLite index (does not touch local folder files)."""
    db.delete_document(doc_id)
    return jsonify({"message": "Document removed from index."})


@app.route("/api/reset", methods=["POST"])
def reset_session():
    """Clears the entire database index and deletes temporary uploaded PDFs."""
    db.clear_all_data()
    for item in UPLOAD_FOLDER.glob("*.pdf"):
        try:
            item.unlink()
        except OSError:
            pass
    return jsonify({"message": "Session reset complete. Index is now empty."})


# ------------------------------------------------------------------
# Start the Local Flask Development Server
# ------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  PDF Search Engine - Project A (Upadhyay Rinku RadheShyam)")
    print("  Running locally at: http://127.0.0.1:5000")
    print("  Press CTRL + C to stop the server.")
    print("=" * 60)
    app.run(host="127.0.0.1", port=5000, debug=True)
