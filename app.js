import { search } from "./js/search.js";
import { getAllDocs } from "./js/get-all-docs.js";
import { updateMethodUI, updateTopK } from "./js/display.js";
import { loadSearchParams, updateSearchURL } from "./js/params.js";

function clearSearch() {
    const queryInput = document.getElementById("query");
    const method = document.getElementById("method")?.value || "boolean";
    const status = document.getElementById("status");

    if (queryInput) {
        queryInput.value = "";
        queryInput.focus();
    }

    if (status) {
        status.textContent = "Query dihapus. Menampilkan semua dokumen.";
        status.className = "";
    }

    // Hapus parameter query dari URL
    updateSearchURL("", method, document.getElementById("topK")?.value);

    // Tampilkan kembali semua dokumen
    getAllDocs();
}

// EVENT LISTENERS
const searchBtn = document.getElementById("searchBtn");
if (searchBtn) {
    searchBtn.addEventListener("click", search);
}

const clearBtn = document.getElementById("clearBtn");
if (clearBtn) {
    clearBtn.addEventListener("click", clearSearch);
}

const queryInput = document.getElementById("query");
if (queryInput) {
    queryInput.addEventListener("keydown", event => {
        if (event.key === "Enter") {
            search();
        }
    });
}

// Ketika metode pencarian berubah
const methodSelect = document.getElementById("method");
if (methodSelect) {
    methodSelect.addEventListener("change", () => updateMethodUI(true));
}

// Ketika topK berubah
const topKSelect = document.getElementById("topK");
if (topKSelect) {
    topKSelect.addEventListener("change", updateTopK);
}

// Inisialisasi aplikasi
async function init() {
    // Ambil parameter pencarian dari URL jika ada
    const query = loadSearchParams();

    // Jalankan ulang pencarian jika URL memiliki query, atau tampilkan semua dokumen awal
    if (query) {
        search();
    } else {
        getAllDocs();
    }
}

init();
