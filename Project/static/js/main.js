/*
====================================================================
CHAPTER 6: main.js — Browser Logic & Asynchronous Fetch API
====================================================================
Project : Project A - PDF Search Engine
Student : Upadhyay Rinku RadheShyam (Enrollment: 2310041270)

What this file does:
    - Connects the HTML interface to our Flask backend using `fetch()`.
    - Handles drag-and-drop multi-PDF uploads without reloading the page.
    - Debounces live search typing so typing smoothly triggers search.
    - Renders highlighted snippet cards, expand-passage buttons, the
      Index Quality Scorecard, Top Terms chips, and CSV/JSON exports.
====================================================================
*/

// Keep the latest search results in memory for CSV / JSON export
let lastSearchResults = [];
let lastQuery = "";
let debounceTimer = null;

// Grab references to HTML elements we will update
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const searchInput = document.getElementById("searchInput");
const statusBanner = document.getElementById("statusBanner");

// -----------------------------------------------------------------
// Helper: Show a temporary notification banner at the top
// -----------------------------------------------------------------
function showBanner(message, type = "info") {
    statusBanner.textContent = message;
    statusBanner.className = `status-banner ${type}`;
    statusBanner.classList.remove("hidden");

    // Auto-hide after 5 seconds
    setTimeout(() => {
        statusBanner.classList.add("hidden");
    }, 5000);
}

// -----------------------------------------------------------------
// 1. Load Corpus Overview, Scorecard, Top Terms & Fallback Logs
// -----------------------------------------------------------------
async function loadOverview() {
    try {
        const res = await fetch("/api/overview");
        const data = await res.json();

        // Update top 4 stat cards
        document.getElementById("statFiles").textContent = data.stats.total_files;
        document.getElementById("statPages").textContent = data.stats.total_pages;
        document.getElementById("statChars").textContent = data.stats.total_chars.toLocaleString();
        document.getElementById("statNulls").textContent = data.stats.total_null_pages;
        document.getElementById("statQuality").textContent = `${data.stats.avg_quality}%`;

        // Update document filter checkboxes in the left sidebar
        const filterBox = document.getElementById("docFilterList");
        if (data.documents.length === 0) {
            filterBox.innerHTML = `<p class="muted small">No PDFs indexed yet.</p>`;
        } else {
            filterBox.innerHTML = data.documents.map(doc => `
                <label class="doc-filter-item">
                    <input type="checkbox" class="doc-checkbox" value="${doc.id}" checked>
                    <span>${escapeHtml(doc.filename)} (${doc.total_pages}p)</span>
                </label>
            `).join("");

            // Re-run search automatically when a user toggles a document filter
            document.querySelectorAll(".doc-checkbox").forEach(cb => {
                cb.addEventListener("change", () => {
                    if (searchInput.value.trim()) runSearch();
                });
            });
        }

        // Update Related Keyword Prompts (Top Terms chips)
        const chipsBox = document.getElementById("keywordPrompts");
        if (data.top_terms.length > 0) {
            chipsBox.innerHTML = `<span class="small muted">Top terms:</span> ` +
                data.top_terms.map(t =>
                    `<button class="chip" data-term="${escapeHtml(t.term)}">${escapeHtml(t.term)} (${t.count})</button>`
                ).join("");

            document.querySelectorAll(".chip").forEach(btn => {
                btn.addEventListener("click", () => {
                    searchInput.value = btn.dataset.term;
                    runSearch();
                });
            });
        } else {
            chipsBox.innerHTML = "";
        }

        // Update Index Quality Scorecard table
        const tbody = document.getElementById("scorecardBody");
        if (data.documents.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="muted">No documents indexed yet.</td></tr>`;
        } else {
            tbody.innerHTML = data.documents.map(doc => {
                let badgeClass = "badge-green";
                if (doc.status.includes("Warning") || doc.status.includes("Unsearchable")) {
                    badgeClass = "badge-yellow";
                } else if (["Encrypted", "Corrupted", "Error", "Missing"].includes(doc.status)) {
                    badgeClass = "badge-red";
                }

                return `
                    <tr>
                        <td>
                            <strong>${escapeHtml(doc.filename)}</strong><br>
                            <span class="small muted">${escapeHtml(doc.status_message)}</span>
                        </td>
                        <td>${doc.total_pages}</td>
                        <td>${doc.null_ratio}% (${doc.null_level})</td>
                        <td><strong>${doc.quality_score}%</strong></td>
                        <td><span class="badge ${badgeClass}">${escapeHtml(doc.status)}</span></td>
                        <td>
                            <button class="btn btn-outline btn-sm" onclick="removeDocument(${doc.id})">Remove</button>
                        </td>
                    </tr>
                `;
            }).join("");
        }

        // Update Live Null & Fallback Log
        const logList = document.getElementById("fallbackLogList");
        if (data.logs.length === 0) {
            logList.innerHTML = `<li class="muted">No null-handling or OCR events logged yet.</li>`;
        } else {
            logList.innerHTML = data.logs.map(log =>
                `<li><strong>[${escapeHtml(log.doc_filename)}]</strong> ${escapeHtml(log.message)}</li>`
            ).join("");
        }
    } catch (err) {
        showBanner("Could not load index overview from server.", "error");
    }
}

// -----------------------------------------------------------------
// 2. Upload PDFs (Drag & Drop or File Picker)
// -----------------------------------------------------------------
async function uploadFiles(fileList) {
    if (!fileList || fileList.length === 0) return;

    const formData = new FormData();
    for (const file of fileList) {
        formData.append("files", file);
    }
    formData.append("null_policy", document.getElementById("nullPolicySelect").value);

    showBanner(`Uploading and indexing ${fileList.length} file(s)...`, "info");

    try {
        const res = await fetch("/api/upload", { method: "POST", body: formData });
        const data = await res.json();
        if (!res.ok) {
            showBanner(data.error || "Upload failed.", "error");
            return;
        }
        showBanner(data.message, "success");
        await loadOverview();
        if (searchInput.value.trim()) runSearch();
    } catch (err) {
        showBanner("Upload failed. Check if the Flask server is running.", "error");
    }
}

// Wire up Dropzone events
dropzone.addEventListener("click", () => fileInput.click());
fileInput.addEventListener("change", (e) => {
    uploadFiles(e.target.files);
    fileInput.value = ""; // reset so the same file can be re-selected if needed
});

dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-over");
});
dropzone.addEventListener("dragleave", () => dropzone.classList.remove("drag-over"));
dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-over");
    uploadFiles(e.dataTransfer.files);
});

// -----------------------------------------------------------------
// 3. Load Bundled Sample PDFs or Index a Local Folder
// -----------------------------------------------------------------
document.getElementById("btnLoadSamples").addEventListener("click", async () => {
    showBanner("Indexing bundled sample PDFs...", "info");
    const policy = document.getElementById("nullPolicySelect").value;

    const res = await fetch("/api/index-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ use_samples: true, null_policy: policy }),
    });
    const data = await res.json();
    if (!res.ok) {
        showBanner(data.error || "Could not load sample PDFs.", "error");
        return;
    }
    showBanner(data.message, "success");
    await loadOverview();
});

document.getElementById("btnIndexFolder").addEventListener("click", async () => {
    const folderPath = document.getElementById("folderPath").value.trim();
    const policy = document.getElementById("nullPolicySelect").value;
    if (!folderPath) {
        showBanner("Please enter a folder path first.", "error");
        return;
    }

    showBanner("Scanning folder for PDFs...", "info");
    const res = await fetch("/api/index-folder", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder_path: folderPath, null_policy: policy }),
    });
    const data = await res.json();
    if (!res.ok) {
        showBanner(data.error || "Folder indexing failed.", "error");
        return;
    }
    showBanner(data.message, "success");
    await loadOverview();
});

// Apply Null Policy & Re-index all existing PDFs
document.getElementById("btnReindex").addEventListener("click", async () => {
    const policy = document.getElementById("nullPolicySelect").value;
    showBanner(`Refreshing index with '${policy}' policy...`, "info");

    const res = await fetch("/api/reindex", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ null_policy: policy }),
    });
    const data = await res.json();
    showBanner(data.message, "success");
    await loadOverview();
    if (searchInput.value.trim()) runSearch();
});

// -----------------------------------------------------------------
// 4. Run Ranked or Exact-Phrase Search (with Debounce)
// -----------------------------------------------------------------
async function runSearch() {
    const query = searchInput.value.trim();
    const resultsContainer = document.getElementById("resultsContainer");
    const digestBox = document.getElementById("digestBox");

    if (!query) {
        resultsContainer.innerHTML = `<p class="muted">Enter a search word or phrase above.</p>`;
        document.getElementById("resultCount").textContent = "";
        digestBox.classList.add("hidden");
        toggleExportButtons(false);
        return;
    }

    // Collect selected document IDs from checkboxes
    const checkedDocs = Array.from(document.querySelectorAll(".doc-checkbox:checked"))
        .map(cb => parseInt(cb.value, 10));

    const mode = document.querySelector('input[name="searchMode"]:checked').value;
    const minPage = document.getElementById("minPage").value;
    const maxPage = document.getElementById("maxPage").value;
    const minScore = document.getElementById("minScore").value;

    try {
        const res = await fetch("/api/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                query,
                mode,
                doc_ids: checkedDocs,
                min_page: minPage,
                max_page: maxPage,
                min_score: minScore,
            }),
        });
        const data = await res.json();

        lastSearchResults = data.results;
        lastQuery = query;
        toggleExportButtons(data.results.length > 0);

        document.getElementById("resultCount").textContent =
            `${data.results.length} matching page(s) found (${data.mode.toUpperCase()})`;

        // Show Extractive Snippet Digest & Match Coverage Delta
        if (data.results.length > 0) {
            digestBox.classList.remove("hidden");
            document.getElementById("coverageBadge").textContent =
                `Coverage: ${data.coverage.matched_pages}/${data.coverage.total_pool_pages} pages (${data.coverage.coverage_pct}%)`;

            document.getElementById("digestList").innerHTML = data.digest
                .map(bullet => `<li>${escapeHtml(bullet)}</li>`)
                .join("");
        } else {
            digestBox.classList.add("hidden");
        }

        // Render Search Result Cards
        if (data.results.length === 0) {
            resultsContainer.innerHTML = `<p class="muted">No matching pages found for "<strong>${escapeHtml(query)}</strong>".</p>`;
            return;
        }

        resultsContainer.innerHTML = data.results.map((item, idx) => `
            <div class="result-item">
                <div class="result-top">
                    <span class="result-title">
                        ${escapeHtml(item.filename)} &mdash; Page ${item.page_number}
                    </span>
                    <div>
                        <span class="badge badge-blue">Score: ${item.score}</span>
                        <span class="badge badge-green">Hits: ${item.hit_count}</span>
                        ${item.recovered_ocr ? `<span class="badge badge-yellow">OCR</span>` : ""}
                    </div>
                </div>
                <p id="snippet-${idx}" class="result-snippet">${item.snippet_html}</p>
                <div class="result-actions">
                    <a href="/pdf/${item.doc_id}#page=${item.page_number}" target="_blank" class="btn btn-primary btn-sm">
                        Open PDF at Page ${item.page_number}
                    </a>
                    <button class="btn btn-outline btn-sm" onclick="toggleExpand(${idx})">
                        Expand Passage
                    </button>
                </div>
            </div>
        `).join("");
    } catch (err) {
        showBanner("Search request failed.", "error");
    }
}

// One-Click Passage Expansion toggle
window.toggleExpand = function (idx) {
    const el = document.getElementById(`snippet-${idx}`);
    const item = lastSearchResults[idx];
    if (!el || !item) return;

    if (el.dataset.expanded === "true") {
        el.innerHTML = item.snippet_html;
        el.dataset.expanded = "false";
    } else {
        el.innerHTML = item.expanded_html;
        el.dataset.expanded = "true";
    }
};

// Debounce live typing (waits 250ms after user stops typing)
searchInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(runSearch, 250);
});

document.getElementById("btnSearch").addEventListener("click", runSearch);
document.querySelectorAll('input[name="searchMode"]').forEach(r => r.addEventListener("change", runSearch));
["minPage", "maxPage", "minScore"].forEach(id => {
    document.getElementById(id).addEventListener("change", () => {
        if (searchInput.value.trim()) runSearch();
    });
});

// -----------------------------------------------------------------
// 5. Export Results (CSV / JSON) & Print Summary
// -----------------------------------------------------------------
function toggleExportButtons(enabled) {
    document.getElementById("btnExportCSV").disabled = !enabled;
    document.getElementById("btnExportJSON").disabled = !enabled;
}

async function exportResults(format) {
    const res = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ format, query: lastQuery, results: lastSearchResults }),
    });
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `pdf_search_results.${format}`;
    a.click();
    URL.revokeObjectURL(url);
}

document.getElementById("btnExportCSV").addEventListener("click", () => exportResults("csv"));
document.getElementById("btnExportJSON").addEventListener("click", () => exportResults("json"));
document.getElementById("btnPrint").addEventListener("click", () => window.print());

// -----------------------------------------------------------------
// 6. Reader Mode vs. Analyst Mode Toggle
// -----------------------------------------------------------------
const btnReader = document.getElementById("btnReaderMode");
const btnAnalyst = document.getElementById("btnAnalystMode");

btnReader.addEventListener("click", () => {
    document.body.classList.add("reader-mode");
    btnReader.classList.add("active");
    btnAnalyst.classList.remove("active");
});

btnAnalyst.addEventListener("click", () => {
    document.body.classList.remove("reader-mode");
    btnAnalyst.classList.add("active");
    btnReader.classList.remove("active");
});

// -----------------------------------------------------------------
// 7. Remove Single Document & Reset Entire Session
// -----------------------------------------------------------------
window.removeDocument = async function (docId) {
    await fetch(`/api/document/${docId}`, { method: "DELETE" });
    showBanner("Document removed from index.", "info");
    await loadOverview();
    if (searchInput.value.trim()) runSearch();
};

document.getElementById("btnReset").addEventListener("click", async () => {
    if (!confirm("Clear all indexed documents and reset this session?")) return;
    await fetch("/api/reset", { method: "POST" });
    searchInput.value = "";
    lastSearchResults = [];
    document.getElementById("resultsContainer").innerHTML = `<p class="muted">Session cleared. Upload PDFs or load sample PDFs to begin.</p>`;
    document.getElementById("digestBox").classList.add("hidden");
    toggleExportButtons(false);
    showBanner("Session reset complete.", "success");
    await loadOverview();
});

// Helper: Escape plain text before inserting into HTML
function escapeHtml(str) {
    if (str === null || str === undefined) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}


// -----------------------------------------------------------------
// 8. Dark Mode & Light Mode Toggle (Saved in browser localStorage)
// -----------------------------------------------------------------
const btnThemeToggle = document.getElementById("btnThemeToggle");

function applyTheme(theme) {
    if (theme === "dark") {
        document.body.classList.add("dark-mode");
        btnThemeToggle.textContent = "Light Mode";
    } else {
        document.body.classList.remove("dark-mode");
        btnThemeToggle.textContent = "Dark Mode";
    }
}

// Restore saved preference when the page loads
const savedTheme = localStorage.getItem("pdf_search_theme") || "light";
applyTheme(savedTheme);

btnThemeToggle.addEventListener("click", () => {
    const isDark = document.body.classList.contains("dark-mode");
    const nextTheme = isDark ? "light" : "dark";
    localStorage.setItem("pdf_search_theme", nextTheme);
    applyTheme(nextTheme);
});

// Initial load when the page opens
loadOverview();
