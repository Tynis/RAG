import json
import time
import matplotlib.pyplot as plt

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# LOAD DATA
with open(
    "chunked_data/clean_interview.json",
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)

texts = [x["text"] for x in data[:300]]

query = "Interview coach là gì?"

MODELS = [

    "sentence-transformers/all-MiniLM-L6-v2",

    "sentence-transformers/all-mpnet-base-v2",

    "intfloat/multilingual-e5-small",

    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",

    "BAAI/bge-small-en-v1.5"
]

model_names = []
scores_list = []
times_list = []

for model_name in MODELS:

    print("\nMODEL:", model_name)

    model = SentenceTransformer(model_name)

    start = time.time()

    # DOC EMBEDDINGS
    doc_embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True,
        batch_size=32
    )

    # QUERY EMBEDDING
    query_embedding = model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    # SIMILARITY
    similarities = cosine_similarity(
        query_embedding,
        doc_embeddings
    )[0]

    top_score = similarities.max()

    end = time.time()

    elapsed = end - start

    short_name = model_name.split("/")[-1]

    model_names.append(short_name)

    scores_list.append(top_score)

    times_list.append(elapsed)

# ===== SCORE CHART =====

plt.figure(figsize=(10,6))

bars = plt.bar(
    model_names,
    scores_list
)

plt.title("Embedding Model Comparison - Similarity Score")

plt.ylabel("Top Similarity Score")

# VALUE LABEL
for bar in bars:

    yval = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        yval,
        round(yval, 3),
        ha='center',
        va='bottom'
    )

plt.xticks(rotation=10)

plt.show()

# ===== TIME CHART =====

plt.figure(figsize=(10,6))

bars = plt.bar(
    model_names,
    times_list
)

plt.title("Embedding Model Comparison - Processing Time")

plt.ylabel("Time (seconds)")

for bar in bars:

    yval = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        yval,
        round(yval, 2),
        ha='center',
        va='bottom'
    )

plt.xticks(rotation=10)

plt.show()