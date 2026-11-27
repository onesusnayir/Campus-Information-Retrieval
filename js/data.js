export let collection = [];
export let invertedIndex = {};
let metadata = {};

export let stopWords = new Set();

export async function loadStopwords() {
    const response = await fetch("./lib/stopwords.json");
    const words = await response.json();

    stopWords = new Set(words);
}

// Helper: Ambil dokumen
export function getDocument(docId) {
    return collection.find(doc => doc.doc_id === docId);
}

// Helper: Amblik Posting list
export function getPostingList(term) {
    return invertedIndex[term]?.posting_list || [];
}

// Load JSON
export async function loadData() {
    try {
        const [collectionResponse, indexResponse, metadataResponse] =
            await Promise.all([
                fetch("./database/collection.json"),
                fetch("./database/inverted_index.json"),
                fetch("./database/index_metadata.json")
            ]);

        if (!collectionResponse.ok ||
            !indexResponse.ok ||
            !metadataResponse.ok) {
            throw new Error("Gagal membaca file JSON.");
        }

        collection = await collectionResponse.json();
        invertedIndex = await indexResponse.json();
        metadata = await metadataResponse.json();

        document.getElementById("status").textContent =
            `Berhasil memuat ${collection.length} dokumen.`;

    } catch (error) {
        document.getElementById("status").textContent =
            "Gagal memuat data. Jalankan aplikasi melalui local server.";

        document.getElementById("status").className = "error";

        console.error(error);
    }
}