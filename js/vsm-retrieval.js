import { Stemmer } from
    "https://esm.sh/sastrawijs@1.1.0";
import {
    collection,
    stopWords,
    getPostingList,
    invertedIndex
} from "./data.js";

const stemmer = new Stemmer();

// PreProcess
function preprocess(text) {
    // Case folding
    text = String(text).toLowerCase();

    // Menghapus karakter khusus
    text = text.replace(/[^a-z0-9\s]/g, " ");

    // Tokenization
    let tokens = text.split(/\s+/).filter(Boolean);

    // Stopword Removal
    tokens = tokens.filter(token => !stopWords.has(token));

    // Stemming
    tokens = tokens.map(token => stemmer.stem(token));

    return tokens;
}

// Vector Space Model (vsm)
export function vectorSpaceModel(query) {

    const queryTokens = preprocess(query);

    if (queryTokens.length === 0) {
        throw new Error("Query tidak boleh kosong.");
    }

    // Menghitung TF query
    const queryTF = {};

    queryTokens.forEach(term => {
        queryTF[term] = (queryTF[term] || 0) + 1;
    });

    // Membentuk vector query menggunakan TF-IDF
    const queryVector = {};

    for (const [term, tf] of Object.entries(queryTF)) {

        const termData = invertedIndex[term];

        if (!termData) continue;

        const idf = termData.idf;

        queryVector[term] = tf * idf;
    }

    // Menghitung panjang vector query
    const queryMagnitude = Math.sqrt(
        Object.values(queryVector)
            .reduce((sum, weight) => sum + weight ** 2, 0)
    );

    if (queryMagnitude === 0) {
        return [];
    }

    // Menghitung cosine similarity
    const results = [];

    for (const document of collection) {

        const docId = document.doc_id;

        let dotProduct = 0;
        let documentMagnitudeSquared = 0;

        // Panjang vector dokumen
        for (const [, termData] of Object.entries(invertedIndex)) {

            const posting = termData.posting_list.find(
                item => item.doc_id === docId
            );

            if (posting) {
                documentMagnitudeSquared += posting.tfidf ** 2;
            }
        }

        // Dot product query dan dokumen
        for (const [term, queryWeight] of Object.entries(queryVector)) {

            const posting = getPostingList(term).find(
                item => item.doc_id === docId
            );

            if (posting) {
                dotProduct += queryWeight * posting.tfidf;
            }
        }

        const documentMagnitude = Math.sqrt(
            documentMagnitudeSquared
        );

        const similarity =
            documentMagnitude === 0
                ? 0
                : dotProduct /
                  (queryMagnitude * documentMagnitude);

        if (similarity > 0) {
            results.push({
                ...document,
                similarity
            });
        }
    }

    // Urutkan berdasarkan similarity tertinggi, lalu tie-breaking berdasarkan doc_id (D1, D2, ...)
    results.sort((a, b) => {
        const diff = b.similarity - a.similarity;
        if (Math.abs(diff) > 1e-12) {
            return diff;
        }

        const numA = parseInt(String(a.doc_id || "").replace(/\D+/g, ""), 10);
        const numB = parseInt(String(b.doc_id || "").replace(/\D+/g, ""), 10);

        if (!Number.isNaN(numA) && !Number.isNaN(numB) && numA !== numB) {
            return numA - numB;
        }

        return String(a.doc_id || "").localeCompare(String(b.doc_id || ""));
    });

    return results;
}