import { updateSearchURL } from "./params.js";
import { search } from "./search.js";

export function updateMethodUI() {
    const method = document.getElementById("method").value;

    const hint = document.getElementById("searchHint");
    const methodDisplay = document.getElementById("method-name");
    const topKContainer = document.getElementById("topK-container");

    if (method === "boolean") {
        hint.textContent =
            "Gunakan operator AND, OR, NOT dan tanda kurung.";

        methodDisplay.textContent = "Boolean Retrieval";
        topKContainer.style.display = "none";
        search();
    } else {
        hint.textContent =
        "Masukkan kata kunci biasa untuk mencari dokumen berdasarkan relevansi.";

        methodDisplay.textContent = "Vector Space Model (VSM)";
        topKContainer.style.display = "block";
        search();
    }
}

export function updateTopK() {
    const TopK = document.getElementById("topK").value;
    search();
    updateSearchURL(undefined, undefined, TopK);
}

// Tampilkan hasil di HTML
export function displayResults(results, method, query) {

    const resultsContainer = document.getElementById("results");
    const resultCount = document.getElementById("resultCount");
    const queryDisplay = document.getElementById("queryDisplay");

    queryDisplay.textContent = query ? `Hasil Query "${query}"` : "";
    resultCount.textContent = `${results.length} dokumen`;

    if (results.length === 0) {
        resultsContainer.innerHTML = `
            <p class="empty">Dokumen tidak ditemukan.</p>
        `;
        return;
    }

    resultsContainer.innerHTML = results.map((document, index) => {

        const rankBadge = method === "vsm"
            ? `<span class="rank">#${index + 1}</span>`
            : "";

        const score = method === "vsm"
            ? `<span class="score">
                Similarity: ${(document.similarity * 100).toFixed(2)}%
               </span>`
            : "";

        const categories = Array.isArray(document.kategori_dokumen)
            ? document.kategori_dokumen.join(", ")
            : (document.kategori_dokumen || "-");

        const tanggal = document.tanggal || document.tanggal_update || "-";

        return `
            <div class="document-card">
                <div class="doc-card-head">
                    ${rankBadge}
                    <h3>${escapeHTML(document.nama_dokumen || "Tanpa judul")}</h3>
                </div>

                ${score}

                <p>
                    <strong>ID:</strong>
                    ${escapeHTML(document.doc_id)}
                </p>

                <p>
                    <strong>Kategori:</strong>
                    ${escapeHTML(categories)}
                </p>

                <p>
                    <strong>Tanggal:</strong>
                    ${escapeHTML(tanggal)}
                </p>

                <a href="${escapeHTML(document.link_dokumen || "#")}"
                   target="_blank"
                   rel="noopener noreferrer">
                    Lihat Dokumen
                </a>
            </div>
        `;
    }).join("");
}

// Mencegah teks dokumen dianggap sebagai HTML
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}