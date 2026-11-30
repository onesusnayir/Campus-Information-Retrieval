import { displayResults } from "./display.js";

export async function getAllDocs() {
    const status = document.getElementById("status");
    const method = document.getElementById("method")?.value || "boolean";
    const query = document.getElementById("query")?.value || "";

    try {
        if (status) {
            status.textContent = "Memuat seluruh dokumen...";
            status.className = "";
        }

        const url = new URL("https://campus-information-retrieval-backen.vercel.app/api/documents");
        const response = await fetch(url);

        if (!response.ok) {
            const errData = await response.json().catch(() => ({}));
            throw new Error(errData.error || errData.message || `Gagal mengambil dokumen (${response.status})`);
        }

        const data = await response.json();
        const results = Array.isArray(data) ? data : (data.results || data.documents || data.data || []);
        const total = data.total ?? results.length;

        if (status) {
            status.textContent = `Berhasil memuat ${total} dokumen.`;
            status.className = "";
        }

        displayResults(results, method, "Semua Dokumen");

        return data;
    } catch (error) {
        if (status) {
            status.textContent = `Gagal memuat dokumen: ${error.message}`;
            status.className = "error";
        }

        displayResults([], method, query);
    }
}
