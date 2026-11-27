import { updateMethodUI } from "./display.js";

// Mengambil parameter dari URL
export function loadSearchParams() {
    const params = new URLSearchParams(window.location.search);

    const query = params.get("query") || "";
    const method = params.get("method");
    const topK = params.get("topK");

    document.getElementById("query").value = query;

    document.getElementById("method").value =
        ["boolean", "vsm"].includes(method) ? method : "boolean";

    document.getElementById("topK").value =
        ["5", "10"].includes(topK) ? topK : "5";

    updateMethodUI();

    return query;
}

// Memperbarui parameter URL
export function updateSearchURL(query, method, topK) {
    const params = new URLSearchParams(window.location.search);

    if (query !== undefined) params.set("query", query);
    if (method !== undefined) params.set("method", method);
    if (topK !== undefined) params.set("topK", topK);
    if(method === 'boolean') params.delete("topK")

    const newURL = `${window.location.pathname}?${params.toString()}`;

    history.replaceState(null, "", newURL);
}
