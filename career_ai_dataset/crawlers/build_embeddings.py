import json
import numpy as np
from sentence_transformers import SentenceTransformer
import os

# MODEL
MODEL_NAME = "intfloat/multilingual-e5-small"

model = SentenceTransformer(MODEL_NAME)

FILES = [
    "clean_interview.json",
    "clean_job_matching.json",
    "clean_roadmap.json",
    "clean_career_advice.json"
]

all_texts = []
all_metadata = []

# LOAD CHUNKED DATA
for file in FILES:

    with open(
        f"chunked_data/{file}",
        "r",
        encoding="utf-8"
    ) as f:

        data = json.load(f)

    for item in data:

        all_texts.append(item["text"])

        all_metadata.append(item)

# LIMIT DATA
MAX_TEXTS = 10000

all_texts = all_texts[:MAX_TEXTS]
all_metadata = all_metadata[:MAX_TEXTS]

print("TOTAL TEXTS:", len(all_texts))

# BUILD EMBEDDINGS
embeddings = model.encode(
    all_texts,
    batch_size=128,
    normalize_embeddings=True,
    convert_to_numpy=True,
    show_progress_bar=True
)

# SAVE
os.makedirs("embeddings", exist_ok=True)

np.save(
    "embeddings/embeddings.npy",
    embeddings
)

with open(
    "embeddings/metadata.json",
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        all_metadata,
        f,
        ensure_ascii=False,
        indent=2
    )

print("EMBEDDING DONE")