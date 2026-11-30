import json
import re
import math
import nltk

from nltk.corpus import stopwords
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from pathlib import Path
from collections import Counter, defaultdict

nltk.download("stopwords", quiet=True)

stop_words = set(stopwords.words("indonesian"))

# Inisialisasi Stemmer Sastrawi
factory = StemmerFactory()
stemmer = factory.create_stemmer()

# File Path
INPUT_FILE = Path("../scrape/collection.json")
COLLECTION_FILE = Path("collection.json")
OUTPUT_INDEX = Path("inverted_index.json")
OUTPUT_METADATA = Path("index_metadata.json")

# Preprocessing untuk menghapus whitespace dan \n
def preprocess_collection(text):
    text = re.sub(r'\s+', ' ', text)
    return text

# PREPROCESSING
def preprocess(text):
    """
    Preprocessing sederhana:
    - Case folding
    - Menghapus karakter selain huruf dan angka
    - Tokenization
    """

    # Lower Case
    text = str(text).lower()

    # Menghapus karakter khusus
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Tokenization
    tokens = text.split()

    # Stopword Removal
    tokens = [
        token for token in tokens
        if token not in stop_words
    ]

    # Stemming
    tokens = [
        stemmer.stem(token)
        for token in tokens
    ]

    return tokens

# Membaca ../scrape/collection
with open(INPUT_FILE, "r", encoding="utf-8") as file:
    collection = json.load(file)

# Filter download_status == success dan konten
collection = [
    item for item in collection
    if item.get("download_status") != "failed"
    and item.get("konten")
]

# Hapus Whitespace dan \n
for item in collection:
    item["nama_dokumen"] = preprocess_collection(item["nama_dokumen"])

# Membuatkan ID
for index, document in enumerate(collection, start=1):
    document["doc_id"] = f"D{index}" 

total_documents = len(collection)

print(f"Total dokumen: {total_documents}")


# Membangun Inverted Index

inverted_index = defaultdict(list)

document_lengths = {}

for document in collection:

    doc_id = document["doc_id"]


    # Menggabungkan judul dan isi dokumen
    title = document.get("nama_dokumen", "")
    content = document.get("konten", "")

    teks = f"{title} {content}"

    # Preprocessing
    tokens = preprocess(teks)

    # Menghitung TF
    term_frequencies = Counter(tokens)

    # Panjang dokumen setelah preprocessing
    document_lengths[doc_id] = len(tokens)

    # Memasukkan term ke posting list
    for term, tf in term_frequencies.items():

        inverted_index[term].append({
            "doc_id": doc_id,
            "tf": tf
        })


# Menghitung DF, IDF, & TF-IDF
final_index = {}

for term, posting_list in inverted_index.items():

    # Document Frequency
    df = len(posting_list)

    # Inverse Document Frequency
    idf = math.log10(total_documents / df)

    # Menghitung TF-IDF setiap dokumen
    for posting in posting_list:

        tf = posting["tf"]

        posting["tfidf"] = round(tf * idf, 6)

    final_index[term] = {
        "df": df,
        "idf": round(idf, 6),
        "posting_list": posting_list
    }


# 6. Metadata Index
average_document_length = (
    sum(document_lengths.values()) / total_documents
    if total_documents > 0 else 0
)

metadata = {
    "total_documents": total_documents,
    "total_terms": len(final_index),
    "average_document_length": round(
        average_document_length, 2
    ),
    "document_lengths": document_lengths
}


# Menyimpan Hasil
# Inverted Index: database/inverted_index.json
# Metadata Index: database/index_metadata.json

with open(COLLECTION_FILE, "w", encoding="utf-8") as file:
    json.dump(
        collection,
        file,
        ensure_ascii=False,
        indent=4
    )

with open(OUTPUT_INDEX, "w", encoding="utf-8") as file:
    json.dump(
        final_index,
        file,
        ensure_ascii=False,
        indent=4
    )

with open(OUTPUT_METADATA, "w", encoding="utf-8") as file:
    json.dump(
        metadata,
        file,
        ensure_ascii=False,
        indent=4
    )


# Menampilkan informasi hasil

print("\nIndexing berhasil!")

print(f"Total dokumen : {total_documents}")
print(f"Total term    : {len(final_index)}")
print(f"Rata-rata panjang dokumen : {average_document_length:.2f}")

print(f"\nInverted index : {OUTPUT_INDEX}")
print(f"\nMetadata       : {OUTPUT_METADATA}")
print(f"Collection       : {COLLECTION_FILE}")
