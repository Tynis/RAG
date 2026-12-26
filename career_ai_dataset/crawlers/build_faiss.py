import faiss
import numpy as np
import os

# LOAD EMBEDDINGS
embeddings = np.load(
    "embeddings/embeddings.npy"
)

print("SHAPE:", embeddings.shape)

dimension = embeddings.shape[1]

# CREATE INDEX
index = faiss.IndexFlatIP(
    dimension
)

# ADD VECTORS
index.add(embeddings)

print("TOTAL VECTORS:", index.ntotal)

# SAVE
os.makedirs("faiss_db", exist_ok=True)

faiss.write_index(
    index,
    "faiss_db/career_rag.index"
)

print("FAISS DONE")