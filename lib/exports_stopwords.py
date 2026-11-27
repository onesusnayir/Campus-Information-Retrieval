import json
from nltk.corpus import stopwords

stop_words = list(stopwords.words('indonesian'))

with open("stopwords.json", "w", encoding="utf-8") as file:
    json.dump(stop_words, file, ensure_ascii=False, indent=4)