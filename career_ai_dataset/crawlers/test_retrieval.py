import faiss
import json
import numpy as np

from sentence_transformers import SentenceTransformer

# MODEL
model = SentenceTransformer(
    "intfloat/multilingual-e5-small"
)

# LOAD INDEX
index = faiss.read_index(
    "faiss_db/career_rag.index"
)

# LOAD METADATA
with open(
    "embeddings/metadata.json",
    "r",
    encoding="utf-8"
) as f:

    metadata = json.load(f)

query = "Interview coach là gì?"

# QUERY EMBEDDING
query_embedding = model.encode(
    [query],
    normalize_embeddings=True,
    convert_to_numpy=True
)

# SEARCH
scores, indices = index.search(
    query_embedding,
    3
)

print("\nQUERY:")
print(query)

print("\nRESULTS:\n")

for i, idx in enumerate(indices[0]):

    print("="*50)

    print("RANK:", i+1)

    print("SCORE:", scores[0][i])

    print("\nTEXT:\n")

    print(metadata[idx]["text"][:1200])