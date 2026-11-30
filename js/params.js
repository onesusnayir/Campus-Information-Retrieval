import { updateMethodUI } from "./display.js";

// Mengambil parameter dari URL
export function loadSearchParams() {
    const params = new URLSearchParams(window.location.search);

    const query = params.get("query") || "";
    const method = params.get("method");
    const topK = params.get("topK");

    const queryInput = document.getElementById("query");
    if (queryInput) queryInput.value = query;

    const methodSelect = document.getElementById("method");
    if (methodSelect) {
        methodSelect.value = ["boolean", "vsm"].includes(method) ? method : "boolean";
    }

    const topKSelect = document.getElementById("topK");
    if (topKSelect) {
        topKSelect.value = ["5", "10"].includes(topK) ? topK : "5";
    }

    updateMethodUI(false);

    return query;
}

// Memperbarui parameter URL
export function updateSearchURL(query, method, topK) {
    const params = new URLSearchParams(window.location.search);

    if (query !== undefined) {
        if (query) {
            params.set("query", query);
        } else {
            params.delete("query");
        }
    }
    if (method !== undefined) params.set("method", method);
    if (topK !== undefined) {
        if (method === "boolean") {
            params.delete("topK");
        } else {
            params.set("topK", topK);
        }
    }

    const nextSearch = params.toString();
    const newURL = nextSearch
        ? `${window.location.pathname}?${nextSearch}`
        : window.location.pathname;

    history.replaceState(null, "", newURL);
}
