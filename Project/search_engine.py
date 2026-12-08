"""
====================================================================
CHAPTER 3: search_engine.py — BM25 Ranking, Snippets & Analytics
====================================================================
Project : Project A - PDF Search Engine
Student : Upadhyay Rinku RadheShyam (Enrollment: 2310041270)

What this file does:
    1. Tokenizes text into clean lowercase words (ignoring common stop
       words like "the", "is", "and" when calculating top keywords).
    2. Ranks matching PDF pages using the BM25 algorithm — written in
       clean, easy-to-read Python so any student can trace the math!
    3. Supports two search modes ("What-If" Sandbox):
         - "bm25"  : Smart multi-word ranked search (default)
         - "exact" : Exact phrase matching
    4. Builds highlighted context snippets (and full expanded passages)
       with HTML escaping so user queries are displayed safely.
    5. Computes Top Terms & Frequency, Related Keyword Prompts, and a
       rule-based Extractive Snippet Digest (no paid LLM API needed!).
====================================================================
"""

import html
import math
import re
from collections import Counter

# Common English stop words ignored during keyword frequency analysis
STOP_WORDS = {
    "the", "and", "for", "that", "with", "this", "from", "are", "was", "were",
    "have", "has", "had", "not", "but", "you", "your", "can", "will", "all",
    "into", "its", "about", "more", "when", "where", "which", "who", "what",
    "how", "why", "use", "used", "using", "also", "one", "two", "page", "each",
    "such", "than", "then", "them", "they", "their", "there", "been", "only",
    "into", "over", "under", "does", "make", "like", "just", "should", "could",
}


def tokenize(text):
    """
    Splits a string into lowercase alphanumeric words.
    Example: "Flask & SQLite 3!" -> ["flask", "sqlite", "3"]
    """
    if not text:
        return []
    return re.findall(r"[a-z0-9]+", text.lower())


def build_snippet(text, query, mode="bm25", window=110):
    """
    Extracts a short preview around the first match in the page and
    safely wraps matched keywords in <mark>...</mark> tags.

    Security note:
        We ALWAYS call `html.escape()` first so special characters like
        <script> inside a PDF or search box can never run as HTML/JS!
    """
    if not text:
        return "", ""

    # Clean extra newlines so the snippet reads smoothly on screen
    clean_text = re.sub(r"\s+", " ", text).strip()
    lower_text = clean_text.lower()

    # Decide which terms to locate and highlight
    if mode == "exact":
        terms = [query.strip().lower()]
    else:
        terms = [t for t in tokenize(query) if len(t) > 1]
        if not terms:
            terms = [query.strip().lower()]

    # Find the earliest position of any search term
    match_pos = -1
    for term in terms:
        pos = lower_text.find(term)
        if pos != -1 and (match_pos == -1 or pos < match_pos):
            match_pos = pos

    if match_pos == -1:
        match_pos = 0

    # Cut a short snippet window (and a wider expanded window) around the match
    start = max(0, match_pos - window)
    end = min(len(clean_text), match_pos + window + len(query))
    short_raw = ("..." if start > 0 else "") + clean_text[start:end] + ("..." if end < len(clean_text) else "")

    exp_start = max(0, match_pos - (window * 3))
    exp_end = min(len(clean_text), match_pos + (window * 3) + len(query))
    expanded_raw = ("..." if exp_start > 0 else "") + clean_text[exp_start:exp_end] + ("..." if exp_end < len(clean_text) else "")

    # Helper to safely escape HTML and highlight matched terms
    def highlight_safe(raw_str):
        safe_str = html.escape(raw_str)
        # Sort longest terms first so partial matches don't break longer ones
        for term in sorted(set(terms), key=len, reverse=True):
            if not term:
                continue
            pattern = re.compile(re.escape(html.escape(term)), re.IGNORECASE)
            safe_str = pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", safe_str)
        return safe_str

    return highlight_safe(short_raw), highlight_safe(expanded_raw)


def search_pages(pages, query, mode="bm25", min_score=0.0):
    """
    Searches across a list of page dicts and returns ranked matches.

    How BM25 works (in simple terms):
        - TF  (Term Frequency): Pages mentioning the word more times score higher.
        - IDF (Inverse Document Frequency): Rare words matter more than common words.
        - Length Normalization: A short page with 2 hits beats a huge page with 2 hits.
    """
    query = (query or "").strip()
    if not query or not pages:
        return []

    # Filter out pages with no text
    valid_pages = [p for p in pages if p.get("text_content")]
    if not valid_pages:
        return []

    results = []

    # --- MODE 1: Exact Phrase Search ---
    if mode == "exact":
        phrase = query.lower()
        for page in valid_pages:
            text_lower = page["text_content"].lower()
            count = text_lower.count(phrase)
            if count > 0:
                # Simple relevance score based on phrase count
                score = round(count * 2.5, 2)
                if score >= min_score:
                    snippet_html, expanded_html = build_snippet(page["text_content"], query, mode="exact")
                    results.append({
                        "doc_id": page["doc_id"],
                        "filename": page["filename"],
                        "title": page.get("title") or page["filename"],
                        "page_number": page["page_number"],
                        "score": score,
                        "hit_count": count,
                        "snippet_html": snippet_html,
                        "expanded_html": expanded_html,
                        "raw_snippet": re.sub(r"<[^>]+>", "", snippet_html),
                        "recovered_ocr": bool(page.get("recovered_ocr")),
                    })

        results.sort(key=lambda r: r["score"], reverse=True)
        return results

    # --- MODE 2: BM25 Ranked Multi-Word Search ---
    query_tokens = tokenize(query)
    if not query_tokens:
        return []

    # Pre-tokenize all pages and calculate average page length
    tokenized_docs = [tokenize(p["text_content"]) for p in valid_pages]
    num_docs = len(tokenized_docs)
    avg_doc_len = sum(len(t) for t in tokenized_docs) / max(num_docs, 1)

    # Count in how many pages each query word appears (Document Frequency)
    doc_freq = {}
    for term in set(query_tokens):
        doc_freq[term] = sum(1 for tokens in tokenized_docs if term in tokens)

    # Standard BM25 tuning constants
    k1 = 1.5
    b = 0.75

    for page, tokens in zip(valid_pages, tokenized_docs):
        token_counts = Counter(tokens)
        doc_len = len(tokens)
        score = 0.0
        total_hits = 0

        for term in query_tokens:
            tf = token_counts.get(term, 0)
            if tf == 0:
                continue
            total_hits += tf
            df = doc_freq.get(term, 0)
            # Smooth IDF formula (stays positive even when corpus is small)
            idf = math.log(((num_docs - df + 0.5) / (df + 0.5)) + 1.0)
            # BM25 term weight
            numerator = tf * (k1 + 1.0)
            denominator = tf + k1 * (1.0 - b + b * (doc_len / max(avg_doc_len, 1.0)))
            score += idf * (numerator / denominator)

        if score > 0 and round(score, 2) >= min_score:
            snippet_html, expanded_html = build_snippet(page["text_content"], query, mode="bm25")
            results.append({
                "doc_id": page["doc_id"],
                "filename": page["filename"],
                "title": page.get("title") or page["filename"],
                "page_number": page["page_number"],
                "score": round(score, 2),
                "hit_count": total_hits,
                "snippet_html": snippet_html,
                "expanded_html": expanded_html,
                "raw_snippet": re.sub(r"<[^>]+>", "", snippet_html),
                "recovered_ocr": bool(page.get("recovered_ocr")),
            })

    # Sort highest relevance score first
    results.sort(key=lambda r: (r["score"], r["hit_count"]), reverse=True)
    return results


def get_top_terms(pages, top_n=12):
    """
    Finds the most frequent meaningful words across all indexed pages.
    Used for both 'Top Terms & Frequency View' and 'Related Keyword Prompts'.
    """
    counter = Counter()
    for page in pages:
        text = page.get("text_content") or ""
        for word in tokenize(text):
            if len(word) >= 3 and word not in STOP_WORDS and not word.isdigit():
                counter[word] += 1

    return [{"term": term, "count": count} for term, count in counter.most_common(top_n)]


def build_extractive_digest(results, max_bullets=3):
    """
    Rule-based Extractive Snippet Digest (no paid external LLM API needed!).
    Picks the top ranked results and turns their cleanest matching sentence
    into short study/summary bullet points.
    """
    bullets = []
    for item in results[:max_bullets]:
        clean = item["raw_snippet"].strip(". ")
        bullets.append(
            f"[{item['filename']} - Page {item['page_number']}] {clean}"
        )
    return bullets
