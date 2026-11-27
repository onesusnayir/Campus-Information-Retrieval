import { loadData, loadStopwords } from "./js/data.js";
import { loadSearchParams } from "./js/params.js";
import { search } from "./js/search.js";
import { updateMethodUI, updateTopK } from "./js/display.js";

// EVENT LISTENERS
document.getElementById("searchBtn")
    .addEventListener("click", search);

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
    .addEventListener("change", updateTopK)

// Inisialisasi aplikasi
async function init() {
    // Ambil parameter pencarian dari URL
    const query = loadSearchParams();

    // Muat seluruh data yang diperlukan
    await Promise.all([
        loadData(),
        loadStopwords()
    ]);

    // Jalankan ulang pencarian jika URL memiliki query
    if (query) {
        search();
    }
}

init();