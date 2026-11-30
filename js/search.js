import { displayResults } from "./display.js";
import { updateSearchURL } from "./params.js";

export async function search() {
    const status = document.getElementById("status");
    const method = document.getElementById("method")?.value || "boolean";
    const queryInput = document.getElementById("query");
    const query = queryInput ? queryInput.value.trim() : "";
    const topK = document.getElementById("topK")?.value || "5";

    if (!query) {
        if (status) {
            status.textContent = "Masukkan kata kunci pencarian.";
            status.className = "error";
        }
        return;
    }

    try {
        if (status) {
            status.textContent = `Sedang mencari dengan ${
                method === "boolean" ? "Boolean Retrieval" : "Vector Space Model"
            }...`;
            status.className = "";
        }

        const url = new URL(`https://campus-information-retrieval-backen.vercel.app/api/search/${method}`);
        url.searchParams.set("query", query);
        if (method === "vsm") {
            url.searchParams.set("topK", topK);
        }

        const response = await fetch(url);
        if (!response.ok) {
            const errData = await response.json().catch(() => ({}));
            throw new Error(errData.error || errData.message || `Pencarian gagal (${response.status})`);
        }

        const data = await response.json();
        const results = Array.isArray(data) ? data : (data.results || data.documents || data.data || []);

        if (status) {
            status.textContent = `Pencarian menggunakan ${
                method === "boolean" ? "Boolean Retrieval" : "Vector Space Model"
            } berhasil. Ditemukan ${results.length} dokumen.`;
            status.className = "";
        }

        // Simpan parameter pencarian ke URL
        updateSearchURL(query, method, topK);

        // Tampilkan hasil pencarian
        displayResults(results, method, query);

        return data;
    } catch (error) {
        if (status) {
            status.textContent = error.message;
            status.className = "error";
        }

        displayResults([], method, query);
    }
}
