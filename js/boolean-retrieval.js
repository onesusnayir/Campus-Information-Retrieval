import { Stemmer } from 
    "https://esm.sh/sastrawijs@1.1.0";
import {
    collection,
    stopWords,
    getPostingList,
    getDocument
} from "./data.js";

const stemmer = new Stemmer()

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

export function booleanRetrieval(query) {
    const tokens = preprocess(query);

    if (tokens.length === 0) {
        throw new Error("Query tidak boleh kosong.");
    }

    // Operator bahasa Inggris dan Indonesia
    const operators = new Set([
        "AND", "OR", "NOT",
        "DAN", "ATAU", "BUKAN"
    ]);

    // Normalisasi operator
    const operatorMap = {
        "AND": "AND",
        "DAN": "AND",
        "OR": "OR",
        "ATAU": "OR",
        "NOT": "NOT",
        "BUKAN": "NOT"
    };

    // Normalisasi token operator
    const normalizedTokens = tokens.map(token =>
        operatorMap[token.toUpperCase()] || token
    );

    let position = 0;

    function parseExpression() {
        let result = parseAnd();

        while (normalizedTokens[position] === "OR") {
            position++;
            const right = parseAnd();

            result = union(result, right);
        }

        return result;
    }

    function parseAnd() {
        let result = parseUnary();

        while (normalizedTokens[position] === "AND") {
            position++;
            const right = parseUnary();

            result = intersection(result, right);
        }

        return result;
    }

    function parseUnary() {
        const token = normalizedTokens[position];

        if (!token) {
            throw new Error("Query tidak lengkap.");
        }

        if (token === "NOT") {
            position++;

            const result = parseUnary();
            const allDocuments = new Set(
                collection.map(doc => doc.doc_id)
            );

            return difference(allDocuments, result);
        }

        if (token === "(") {
            position++;

            const result = parseExpression();

            if (normalizedTokens[position] !== ")") {
                throw new Error("Kurung tutup tidak ditemukan.");
            }

            position++;
            return result;
        }

        if (token === ")" || operators.has(token.toUpperCase())) {
            throw new Error("Format query Boolean tidak valid.");
        }

        position++;

        return new Set(
            getPostingList(token.toLowerCase())
                .map(item => item.doc_id)
        );
    }

    const result = parseExpression();

    if (position !== normalizedTokens.length) {
        throw new Error("Format query Boolean tidak valid.");
    }

    return [...result].map(getDocument).filter(Boolean);
}

// Operasi AND
function intersection(setA, setB) {
    return new Set(
        [...setA].filter(item => setB.has(item))
    );
}

// Operasi OR
function union(setA, setB) {
    return new Set([...setA, ...setB]);
}


// Operasi NOT
function difference(setA, setB) {
    return new Set(
        [...setA].filter(item => !setB.has(item))
    );
}