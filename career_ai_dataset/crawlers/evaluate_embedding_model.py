import json
import numpy as np
import matplotlib.pyplot as plt

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# =========================
# MODEL
# =========================

MODEL_NAME = "intfloat/multilingual-e5-small"

model = SentenceTransformer(MODEL_NAME)

# =========================
# LOAD DATA
# =========================

with open(
    "chunked_data/clean_interview.json",
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)

texts = [x["text"] for x in data[:300]]

# =========================
# TEST QUERY
# =========================

query = "giỏi AI làm gì?"

expected_keywords = [
    "AI",
    "giỏi",
    "ngành"
]

# =========================
# EMBEDDINGS
# =========================

doc_embeddings = model.encode(
    texts,
    normalize_embeddings=True,
    convert_to_numpy=True,
    batch_size=32
)

query_embedding = model.encode(
    [query],
    normalize_embeddings=True,
    convert_to_numpy=True
)

# =========================
# RETRIEVAL
# =========================

similarities = cosine_similarity(
    query_embedding,
    doc_embeddings
)[0]

top_k = 5

top_indices = similarities.argsort()[-top_k:][::-1]

retrieved_texts = [texts[i] for i in top_indices]

# =========================
# METRICS
# =========================

# COSINE
cosine_score = similarities[top_indices[0]]

# PRECISION
relevant_count = 0

for text in retrieved_texts:

    lower = text.lower()

    for keyword in expected_keywords:

        if keyword.lower() in lower:

            relevant_count += 1
            break

precision_at_k = relevant_count / top_k

# RECALL
total_relevant_possible = top_k

recall_at_k = relevant_count / total_relevant_possible

# F1
if precision_at_k + recall_at_k > 0:

    f1_score = (
        2 * precision_at_k * recall_at_k
    ) / (
        precision_at_k + recall_at_k
    )

else:

    f1_score = 0

# =========================
# PRINT RESULTS
# =========================

print("\n===== EVALUATION RESULTS =====\n")

print("Cosine Similarity:", round(cosine_score, 3))

print("Precision@5:", round(precision_at_k, 3))

print("Recall@5:", round(recall_at_k, 3))

print("F1 Score:", round(f1_score, 3))

# =========================
# BAR CHART
# =========================

metrics = [
    "Cosine",
    "Precision@5",
    "Recall@5",
    "F1"
]

values = [
    cosine_score,
    precision_at_k,
    recall_at_k,
    f1_score,
]

plt.figure(figsize=(10,6))

bars = plt.bar(
    metrics,
    values
)

plt.title(
    "Embedding Model Evaluation"
)

plt.ylim(0,1)

# VALUE LABELS
for bar in bars:

    yval = bar.get_height()

    plt.text(
        bar.get_x() + bar.get_width()/2,
        yval,
        round(yval, 3),
        ha='center',
        va='bottom'
    )

plt.show()