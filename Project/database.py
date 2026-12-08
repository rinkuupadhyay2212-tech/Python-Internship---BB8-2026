"""
====================================================================
CHAPTER 1: database.py — SQLite Database Storage
====================================================================
Project : Project A - PDF Search Engine
Student : Upadhyay Rinku RadheShyam (Enrollment: 2310041270)

What this file does:
    This file manages our local SQLite database (`pdf_index.db`).
    Instead of re-reading every PDF from disk on every search, we save:
      1. `documents` table -> File name, path, author, title, page count,
                              null-page ratio, quality score, and status.
      2. `pages` table     -> The extracted text of every single page,
                              linked to its parent document.
      3. `fallback_logs`   -> Live log of null-value handling and OCR actions.

Why SQLite?
    SQLite comes built right into Python (no separate database server
    to install!). It stores everything neatly in one local `.db` file.
====================================================================
"""

import sqlite3
from pathlib import Path

# The database file will be created automatically inside the project folder.
DB_PATH = Path(__file__).parent / "pdf_index.db"


def get_connection(db_path=None):
    """
    Opens a connection to the SQLite database.
    Setting `row_factory = sqlite3.Row` lets us access columns by name
    like `row["filename"]` instead of confusing numbers like `row[1]`.
    """
    target = str(db_path or DB_PATH)
    conn = sqlite3.connect(target)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys so deleting a document automatically deletes its pages
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path=None):
    """
    Creates all required tables if they do not exist yet.
    Safe to call every time the Flask app starts.
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    # Table 1: Stores one row per indexed PDF file
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            filename        TEXT NOT NULL,
            filepath        TEXT NOT NULL UNIQUE,
            file_size       INTEGER DEFAULT 0,
            last_modified   REAL DEFAULT 0,
            title           TEXT,
            author          TEXT,
            total_pages     INTEGER DEFAULT 0,
            null_pages      INTEGER DEFAULT 0,
            null_ratio      REAL DEFAULT 0.0,
            null_level      TEXT DEFAULT 'Low',
            policy_applied  TEXT DEFAULT 'auto',
            quality_score   REAL DEFAULT 100.0,
            status          TEXT DEFAULT 'Indexed',
            status_message  TEXT DEFAULT '',
            indexed_at      TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Table 2: Stores the text of each page for every indexed PDF
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pages (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id          INTEGER NOT NULL,
            page_number     INTEGER NOT NULL,
            text_content    TEXT,
            char_count      INTEGER DEFAULT 0,
            is_null_page    INTEGER DEFAULT 0,
            recovered_ocr   INTEGER DEFAULT 0,
            FOREIGN KEY (doc_id) REFERENCES documents(id) ON DELETE CASCADE
        );
    """)

    # Table 3: Stores the Live Null & Fallback Log messages
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fallback_logs (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_filename    TEXT NOT NULL,
            message         TEXT NOT NULL,
            created_at      TEXT DEFAULT CURRENT_TIMESTAMP
        );
    """)

    conn.commit()
    conn.close()


def save_document_and_pages(doc_info, pages_list, log_messages=None, db_path=None):
    """
    Saves (or updates) a PDF document and all of its pages in the database.

    How duplicate prevention works:
        If the same file path was already indexed before, we delete the old
        record first and insert the fresh data. That way refreshing the index
        NEVER creates duplicate search results!
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    # Step 1: Check if this exact filepath is already in our database
    cursor.execute("SELECT id FROM documents WHERE filepath = ?", (doc_info["filepath"],))
    existing = cursor.fetchone()
    if existing:
        # Deleting the document automatically deletes its old pages (ON DELETE CASCADE)
        cursor.execute("DELETE FROM documents WHERE id = ?", (existing["id"],))

    # Step 2: Insert the document summary row
    cursor.execute("""
        INSERT INTO documents (
            filename, filepath, file_size, last_modified,
            title, author, total_pages, null_pages, null_ratio,
            null_level, policy_applied, quality_score, status, status_message
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        doc_info["filename"],
        doc_info["filepath"],
        doc_info.get("file_size", 0),
        doc_info.get("last_modified", 0),
        doc_info.get("title"),
        doc_info.get("author"),
        doc_info.get("total_pages", 0),
        doc_info.get("null_pages", 0),
        doc_info.get("null_ratio", 0.0),
        doc_info.get("null_level", "Low"),
        doc_info.get("policy_applied", "auto"),
        doc_info.get("quality_score", 100.0),
        doc_info.get("status", "Indexed"),
        doc_info.get("status_message", ""),
    ))

    doc_id = cursor.lastrowid

    # Step 3: Insert every extracted page
    for page in pages_list:
        cursor.execute("""
            INSERT INTO pages (
                doc_id, page_number, text_content,
                char_count, is_null_page, recovered_ocr
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (
            doc_id,
            page["page_number"],
            page["text_content"],
            page["char_count"],
            1 if page.get("is_null_page") else 0,
            1 if page.get("recovered_ocr") else 0,
        ))

    # Step 4: Save any Null/OCR fallback log messages for transparency
    if log_messages:
        for msg in log_messages:
            cursor.execute(
                "INSERT INTO fallback_logs (doc_filename, message) VALUES (?, ?)",
                (doc_info["filename"], msg),
            )

    conn.commit()
    conn.close()
    return doc_id


def get_all_documents(db_path=None):
    """Returns a list of all indexed documents (as plain Python dicts)."""
    conn = get_connection(db_path)
    rows = conn.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_document_by_id(doc_id, db_path=None):
    """Finds a single document by its ID, or returns None if not found."""
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_searchable_pages(doc_ids=None, min_page=None, max_page=None, db_path=None):
    """
    Loads all indexed pages (joined with their document info) for searching.
    Supports optional filters:
      - doc_ids : list of document IDs to search inside
      - min_page / max_page : limit search to a specific page range
    """
    conn = get_connection(db_path)

    query = """
        SELECT
            p.id AS page_id,
            p.doc_id,
            p.page_number,
            p.text_content,
            p.char_count,
            p.is_null_page,
            p.recovered_ocr,
            d.filename,
            d.filepath,
            d.title,
            d.author,
            d.status
        FROM pages p
        JOIN documents d ON p.doc_id = d.id
        WHERE 1 = 1
    """
    params = []

    if doc_ids:
        placeholders = ",".join("?" for _ in doc_ids)
        query += f" AND p.doc_id IN ({placeholders})"
        params.extend(doc_ids)

    if min_page is not None:
        query += " AND p.page_number >= ?"
        params.append(min_page)

    if max_page is not None:
        query += " AND p.page_number <= ?"
        params.append(max_page)

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_fallback_logs(limit=40, db_path=None):
    """Returns the most recent Null & Fallback log entries."""
    conn = get_connection(db_path)
    rows = conn.execute(
        "SELECT * FROM fallback_logs ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_document(doc_id, db_path=None):
    """Deletes one document (and its pages) from the database."""
    conn = get_connection(db_path)
    conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    conn.commit()
    conn.close()


def clear_all_data(db_path=None):
    """Wipes all documents, pages, and logs for a fresh session reset."""
    conn = get_connection(db_path)
    conn.execute("DELETE FROM pages;")
    conn.execute("DELETE FROM documents;")
    conn.execute("DELETE FROM fallback_logs;")
    conn.commit()
    conn.close()
