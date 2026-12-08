"""
====================================================================
CHAPTER 2: pdf_processor.py — Reading PDFs, OCR & Null-Value Policy
====================================================================
Project : Project A - PDF Search Engine
Student : Upadhyay Rinku RadheShyam (Enrollment: 2310041270)

What this file does:
    1. Safely checks if a file is valid (not missing, not 0-byte, not
       corrupted, and not password-protected).
    2. Extracts text one page at a time using PyMuPDF (`fitz`) or `pypdf`.
       Supporting both makes the project easy to run on any college PC!
    3. Applies the project's Null-Value Handling Policy:
         - Low (< 5% empty pages)      -> Keep as Null (no fake text)
         - Moderate (5% to 40% empty)  -> Smart Fill (OCR fallback if
                                          available, empty string "", and
                                          fallback metadata like "Untitled")
         - High (> 50% empty pages)    -> Keep as Null + Display Warning in
                                          the Index Quality Scorecard
    4. Allows the user to override the null policy per session:
         'auto', 'keep_null', 'drop_empty', 'run_ocr', 'fill_metadata'
====================================================================
"""

import os
from pathlib import Path

# Try importing PyMuPDF (fitz) first, and also pypdf as a clean fallback
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

try:
    from pypdf import PdfReader
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False

# Optional OCR libraries (only used if installed on the system)
try:
    import pytesseract
    from PIL import Image
    HAS_OCR = True
except ImportError:
    HAS_OCR = False


def _try_ocr_on_fitz_page(fitz_page):
    """
    Helper function: converts a scanned PDF page into an image and runs
    Tesseract OCR on it. Returns extracted text, or "" if OCR is unavailable.
    """
    if not HAS_OCR:
        return ""
    try:
        # Render page to an in-memory image (150 DPI is a good balance of speed & clarity)
        pix = fitz_page.get_pixmap(dpi=150)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(img)
        return text.strip()
    except Exception:
        # If Tesseract binary is not installed in Windows PATH, fail gracefully
        return ""


def _extract_raw_pages(filepath, allow_ocr=False):
    """
    Reads the PDF file and returns:
        (raw_pages, metadata, error_status, error_message)

    Each item in raw_pages looks like:
        {"page_number": 1, "raw_text": "...", "recovered_ocr": False}
    """
    path = Path(filepath)

    # Check 1: Does the file exist?
    if not path.exists():
        return [], {}, "Missing", "File could not be found on disk."

    # Check 2: Is it a PDF file?
    if path.suffix.lower() != ".pdf":
        return [], {}, "Error", "Unsupported file type. Please upload a .pdf file."

    # Check 3: Is it a zero-byte (empty) file?
    if path.stat().st_size == 0:
        return [], {}, "Error", "Zero-byte file: this PDF is completely empty (0 KB)."

    raw_pages = []
    metadata = {"title": None, "author": None}

    # --- METHOD A: PyMuPDF (fitz) — Fast and supports OCR rendering ---
    if HAS_PYMUPDF:
        try:
            doc = fitz.open(str(path))
        except Exception as e:
            return [], {}, "Corrupted", f"Could not open PDF (damaged or invalid file): {e}"

        # Check if the PDF is password-protected / encrypted
        if doc.needs_pass:
            doc.close()
            return [], {}, "Encrypted", "Password-protected PDF. Please unlock it before indexing."

        # Read document metadata (may be empty/null)
        meta = doc.metadata or {}
        metadata["title"] = (meta.get("title") or "").strip() or None
        metadata["author"] = (meta.get("author") or "").strip() or None

        # Loop through every page one by one
        for idx in range(len(doc)):
            page = doc[idx]
            text = (page.get_text("text") or "").strip()
            recovered_ocr = False

            # If no selectable text was found and OCR is requested, try OCR
            if not text and allow_ocr:
                ocr_text = _try_ocr_on_fitz_page(page)
                if ocr_text:
                    text = ocr_text
                    recovered_ocr = True

            raw_pages.append({
                "page_number": idx + 1,
                "raw_text": text if text else None,
                "recovered_ocr": recovered_ocr,
            })

        doc.close()
        return raw_pages, metadata, "OK", ""

    # --- METHOD B: pypdf fallback — Pure Python, no C compiler needed ---
    if HAS_PYPDF:
        try:
            reader = PdfReader(str(path))
        except Exception as e:
            return [], {}, "Corrupted", f"Could not open PDF (damaged or invalid file): {e}"

        if reader.is_encrypted:
            return [], {}, "Encrypted", "Password-protected PDF. Please unlock it before indexing."

        meta = reader.metadata or {}
        metadata["title"] = (meta.get("/Title") or "").strip() or None
        metadata["author"] = (meta.get("/Author") or "").strip() or None

        for idx, page in enumerate(reader.pages):
            try:
                text = (page.extract_text() or "").strip()
            except Exception:
                text = ""

            raw_pages.append({
                "page_number": idx + 1,
                "raw_text": text if text else None,
                "recovered_ocr": False,
            })

        return raw_pages, metadata, "OK", ""

    # If neither library is installed
    return [], {}, "Error", "Neither PyMuPDF (fitz) nor pypdf is installed. Run: pip install -r requirements.txt"


def process_pdf(filepath, null_policy="auto"):
    """
    Main function to process a single PDF file.
    Applies the Null-Value Handling Policy and calculates the Index Quality Score.

    Parameters:
        filepath    : Full path to the PDF file on disk.
        null_policy : One of:
                        'auto'          -> Default threshold policy (Low / Moderate / High)
                        'keep_null'     -> Keep blank pages as None
                        'drop_empty'    -> Remove blank pages from index
                        'run_ocr'       -> Try OCR on all blank pages
                        'fill_metadata' -> Fill missing title/author with defaults

    Returns:
        (doc_info_dict, processed_pages_list, log_messages_list)
    """
    path = Path(filepath)
    filename = path.name
    file_size = path.stat().st_size if path.exists() else 0
    last_modified = path.stat().st_mtime if path.exists() else 0

    # Decide whether to attempt OCR during extraction
    should_try_ocr = null_policy in ("auto", "run_ocr")

    # Step 1: Extract raw pages
    raw_pages, metadata, status, err_msg = _extract_raw_pages(filepath, allow_ocr=should_try_ocr)

    # If the PDF failed to open (encrypted, corrupted, 0-byte, etc.), record its error cleanly
    if status != "OK":
        doc_info = {
            "filename": filename,
            "filepath": str(path.resolve()),
            "file_size": file_size,
            "last_modified": last_modified,
            "title": "Unavailable",
            "author": "Unknown",
            "total_pages": 0,
            "null_pages": 0,
            "null_ratio": 100.0,
            "null_level": "High",
            "policy_applied": null_policy,
            "quality_score": 0.0,
            "status": status,
            "status_message": err_msg,
        }
        return doc_info, [], [f"Document '{filename}' skipped ({status}): {err_msg}"]

    # Step 2: Count empty (null) pages and OCR-recovered pages
    total_pages = len(raw_pages)
    ocr_recovered_count = sum(1 for p in raw_pages if p["recovered_ocr"])
    null_pages_count = sum(1 for p in raw_pages if p["raw_text"] is None)

    null_ratio = round((null_pages_count / total_pages) * 100, 1) if total_pages > 0 else 100.0

    # Step 3: Classify Null / Missing Content Level (from project specification)
    #   - Low      : < 5% (or 0 null pages)
    #   - Moderate : 5% to 50% (covers the 5%-40% band and up to 50%)
    #   - High     : > 50% empty/scanned pages
    if null_ratio > 50.0:
        null_level = "High"
    elif null_ratio >= 5.0:
        null_level = "Moderate"
    else:
        null_level = "Low"

    # Step 4: Apply the Null-Value Handling Policy and build transparent log messages
    logs = []
    title = metadata.get("title")
    author = metadata.get("author")

    # Metadata fallback logic
    if null_policy in ("auto", "fill_metadata") and (null_level == "Moderate" or null_policy == "fill_metadata"):
        if not title:
            title = path.stem.replace("_", " ")  # Smart fallback: use filename without .pdf
            logs.append(f"'{filename}': Missing Title metadata filled with '{title}'.")
        if not author:
            author = "Unknown"
            logs.append(f"'{filename}': Missing Author metadata filled with 'Unknown'.")
    else:
        title = title or "Untitled"
        author = author or "Unknown"

    if ocr_recovered_count > 0:
        logs.append(
            f"Document '{filename}': Recovered text on {ocr_recovered_count} scanned page(s) via OCR."
        )

    # Process each page according to the active policy
    processed_pages = []
    dropped_count = 0

    for p in raw_pages:
        is_null = p["raw_text"] is None

        if is_null:
            if null_policy == "drop_empty":
                # Skip empty pages when user explicitly chooses Drop Empty
                dropped_count += 1
                continue
            elif null_policy == "auto" and null_level == "Moderate":
                # Moderate smart fill: store empty string "" so searches never crash on None
                page_text = ""
            else:
                # Low or High (or explicit keep_null): keep as None
                page_text = None
        else:
            page_text = p["raw_text"]

        processed_pages.append({
            "page_number": p["page_number"],
            "text_content": page_text,
            "char_count": len(page_text) if page_text else 0,
            "is_null_page": is_null,
            "recovered_ocr": p["recovered_ocr"],
        })

    # Add human-readable summary log for null pages
    if null_pages_count > 0:
        if null_policy == "drop_empty":
            logs.append(
                f"Document '{filename}' had {null_pages_count} null page(s) ({null_ratio}%) — Dropped {dropped_count} empty page(s)."
            )
        elif null_level == "High":
            logs.append(
                f"WARNING: '{filename}' has {null_pages_count}/{total_pages} null/scanned pages ({null_ratio}%). Kept as Null and flagged in Quality Scorecard."
            )
        elif null_level == "Moderate":
            ocr_note = " (Install Tesseract OCR to recover scanned text)" if not HAS_OCR else ""
            logs.append(
                f"Document '{filename}' had {null_pages_count} null page(s) ({null_ratio}%) — Applied Smart Fill ('') to keep search stable.{ocr_note}"
            )
        else:
            logs.append(
                f"Document '{filename}' had {null_pages_count} null page(s) ({null_ratio}%) — Kept as Null (Low threshold)."
            )

    # Step 5: Compute the Index Quality Score (0 to 100)
    #   - 85% weight on text coverage (non-null pages)
    #   - 15% weight on having clean metadata (title + author)
    text_coverage = ((total_pages - null_pages_count) / total_pages) * 85.0 if total_pages > 0 else 0.0
    meta_bonus = (7.5 if metadata.get("title") else 0.0) + (7.5 if metadata.get("author") else 0.0)
    quality_score = round(min(100.0, text_coverage + meta_bonus), 1)

    # Determine friendly document status
    if total_pages == 0 or null_pages_count == total_pages:
        doc_status = "Unsearchable (Scanned)"
        status_msg = "No selectable text found. This PDF appears to be scanned images only."
    elif null_level == "High":
        doc_status = "Warning (High Nulls)"
        status_msg = f"{null_ratio}% of pages have no selectable text."
    else:
        doc_status = "Indexed"
        status_msg = f"Ready ({total_pages - null_pages_count}/{total_pages} pages searchable)."

    doc_info = {
        "filename": filename,
        "filepath": str(path.resolve()),
        "file_size": file_size,
        "last_modified": last_modified,
        "title": title,
        "author": author,
        "total_pages": total_pages,
        "null_pages": null_pages_count,
        "null_ratio": null_ratio,
        "null_level": null_level,
        "policy_applied": null_policy,
        "quality_score": quality_score,
        "status": doc_status,
        "status_message": status_msg,
    }

    return doc_info, processed_pages, logs
