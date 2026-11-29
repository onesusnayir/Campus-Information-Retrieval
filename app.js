import { loadData, loadStopwords, collection } from "./js/data.js";
import { loadSearchParams } from "./js/params.js";
import { search } from "./js/search.js";
import { updateMethodUI, updateTopK, displayResults } from "./js/display.js";

function clearSearch() {
    const queryInput = document.getElementById("query");
    const method = document.getElementById("method").value;
    const status = document.getElementById("status");

    queryInput.value = "";
    displayResults([], method, "");
    document.getElementById("queryDisplay").textContent = "";

    status.textContent = "Query dan hasil pencarian dihapus.";
    status.className = "";

    const params = new URLSearchParams(window.location.search);
    params.delete("query");
    const nextSearch = params.toString();
    const newURL = nextSearch
        ? `${window.location.pathname}?${nextSearch}`
        : window.location.pathname;
    history.replaceState(null, "", newURL);

    queryInput.focus();
}

// EVENT LISTENERS
document.getElementById("searchBtn")
    .addEventListener("click", search);

document.getElementById("clearBtn")
    .addEventListener("click", clearSearch);

document.getElementById("query")
    .addEventListener("keydown", event => {
        if (event.key === "Enter") {
            search();
        }
    });

// Ketika metode pencarian berubah
document.getElementById("method")
    .addEventListener("change", updateMethodUI);

document.getElementById("topK")
    .addEventListener("change", updateTopK);

// Inisialisasi aplikasi
async function init() {
    // Ambil parameter pencarian dari URL
    const query = loadSearchParams();

    // Muat seluruh data yang diperlukan
    await Promise.all([
        loadData(),
        loadStopwords()
    ]);

    // Jalankan ulang pencarian jika URL memiliki query, atau tampilkan semua dokumen awal
    if (query) {
        search();
    } else {
        const method = document.getElementById("method").value;
        displayResults(collection, method, "Semua Dokumen");
        document.getElementById("status").textContent =
            `Berhasil memuat ${collection.length} dokumen.`;
        document.getElementById("status").className = "";
    }
}

init();