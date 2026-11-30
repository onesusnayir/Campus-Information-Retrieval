import { updateSearchURL } from "./params.js";
import { search } from "./search.js";

export function updateMethodUI(shouldSearch = false) {
    const methodSelect = document.getElementById("method");
    const method = methodSelect ? methodSelect.value : "boolean";

    const hint = document.getElementById("searchHint");
    const methodDisplay = document.getElementById("method-name");
    const topKContainer = document.getElementById("topK-container");

    if (method === "boolean") {
        if (hint) {
            hint.textContent = "Gunakan operator AND, OR, NOT dan tanda kurung.";
        }
        if (methodDisplay) {
            methodDisplay.textContent = "Boolean Retrieval";
        }
        if (topKContainer) {
            topKContainer.style.display = "none";
        }
    } else {
        if (hint) {
            hint.textContent = "Masukkan kata kunci biasa untuk mencari dokumen berdasarkan relevansi.";
        }
        if (methodDisplay) {
            methodDisplay.textContent = "Vector Space Model (VSM)";
        }
        if (topKContainer) {
            topKContainer.style.display = "block";
        }
    }

    const query = document.getElementById("query")?.value.trim();
    if (shouldSearch && query) {
        search();
    }
}

export function updateTopK() {
    const topK = document.getElementById("topK")?.value;
    const query = document.getElementById("query")?.value.trim();

    if (query) {
        search();
    }
    updateSearchURL(undefined, undefined, topK);
}

// Tampilkan hasil di HTML
export function displayResults(results, method, query) {
    const resultsContainer = document.getElementById("results");
    const resultCount = document.getElementById("resultCount");
    const queryDisplay = document.getElementById("queryDisplay");

    if (queryDisplay) {
        if (query === "Semua Dokumen") {
            queryDisplay.textContent = "Semua Dokumen";
        } else {
            queryDisplay.textContent = query ? `Hasil Query "${query}"` : "";
        }
    }

    if (resultCount) {
        resultCount.textContent = `${results.length} dokumen`;
    }

    if (!resultsContainer) return;

    if (results.length === 0) {
        resultsContainer.innerHTML = `
            <p class="empty">Dokumen tidak ditemukan.</p>
        `;
        return;
    }

    resultsContainer.innerHTML = results.map((document, index) => {
        const hasSimilarity = document.similarity !== undefined || document.score !== undefined;
        const rankBadge = (method === "vsm" && hasSimilarity)
            ? `<span class="rank">#${index + 1}</span>`
            : "";

        const simValue = typeof document.similarity === "number"
            ? (document.similarity * 100).toFixed(2)
            : (document.score !== undefined && !Number.isNaN(Number(document.score))
                ? (Number(document.score) * 100).toFixed(2)
                : null);

        const score = (method === "vsm" && simValue !== null)
            ? `<span class="score">
                Cosine: ${simValue}%
               </span>`
            : "";

        const categories = Array.isArray(document.kategori_dokumen)
            ? document.kategori_dokumen.join(", ")
            : (document.kategori_dokumen || "-");

        const tanggal = document.tanggal || document.tanggal_update || "-";
        const konten = document.konten || "";

        return `
            <div class="document-card">
                <div class="doc-card-head">
                    ${rankBadge}
                    <h3>${escapeHTML(document.nama_dokumen || document.title || "Tanpa judul")}</h3>
                </div>

                ${score}

                <p>
                    <strong>ID:</strong>
                    ${escapeHTML(document.doc_id || document.id || "-")}
                </p>

                <p>
                    <strong>Kategori:</strong>
                    ${escapeHTML(categories)}
                </p>

                <p>
                    <strong>Tanggal:</strong>
                    ${escapeHTML(tanggal)}
                </p>
                
                ${konten ? `
                <p class="konten-preview">
                    ${escapeHTML(konten)}
                </p>` : ""}

                <a href="${escapeHTML(document.link_dokumen || document.link || "#")}"
                   target="_blank"
                   rel="noopener noreferrer">
                    Lihat Dokumen
                </a>
            </div>
        `;
    }).join("");
}

// Mencegah teks dokumen dianggap sebagai HTML
export function escapeHTML(value) {
    if (value === null || value === undefined) return "";
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}
