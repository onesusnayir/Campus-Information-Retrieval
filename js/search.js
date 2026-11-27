import { updateSearchURL } from "./params.js";
import { booleanRetrieval } from "./boolean-retrieval.js";
import { vectorSpaceModel } from "./vsm-retrieval.js";
import { displayResults } from "./display.js";

// Fungsi Pencarian
export function search() {
    const query = document.getElementById("query").value.trim();

    const method = document.getElementById("method").value;
    const topK = parseInt(document.getElementById("topK").value) || undefined;

    const status = document.getElementById("status");

    if (!query) {
        status.textContent = "Masukkan kata kunci pencarian.";
        status.className = "error";
        return;
    }

    try {
        let results;
        
        if (method === "boolean") {
            results = booleanRetrieval(query);
        } else {
            results = vectorSpaceModel(query);
            results = results.slice(0, topK);
        }
        
        status.textContent = `Pencarian menggunakan ${
            method === "boolean"
            ? "Boolean Retrieval"
            : "Vector Space Model"
        } berhasil.`;
        
        status.className = "";
        
        // Simpan parameter pencarian ke URL
        updateSearchURL(query, method, topK);
        // Tampilkan hasil pencarian
        displayResults(results, method, query);

    } catch (error) {
        status.textContent = error.message;
        status.className = "error";

        displayResults([], method, query);
    }
}