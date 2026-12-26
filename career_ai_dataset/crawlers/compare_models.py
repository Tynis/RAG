import json
import time

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# LOAD SAMPLE DATA
with open(
    "chunked_data/clean_interview.json",
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)

# SAMPLE DATA
texts = [x["text"] for x in data[:1000]]

# TEST QUERY
query = "Interview coach là gì?"

# MODELS
MODELS = [

    "sentence-transformers/all-MiniLM-L6-v2",

    "sentence-transformers/all-mpnet-base-v2",

    "intfloat/multilingual-e5-small",

    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",

    "BAAI/bge-small-en-v1.5"
]

for model_name in MODELS:

    print("\n" + "="*70)

    print("MODEL:", model_name)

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

    # COSINE SIMILARITY
    similarities = cosine_similarity(
        query_embedding,
        doc_embeddings
    )[0]

    # TOP RESULT
    top_idx = similarities.argmax()

    end = time.time()

    print("TOP SCORE:", similarities[top_idx])

    print("TIME:", round(end - start, 2), "seconds")

    print("\nTOP RESULT:\n")

    print(texts[top_idx][:1200])
    