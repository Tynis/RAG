import json
import os

FILES = [
    "clean_interview.json",
    "clean_job_matching.json",
    "clean_roadmap.json",
    "clean_career_advice.json"
]

os.makedirs("chunked_data", exist_ok=True)

CHUNK_SIZE = 300
OVERLAP = 50

def chunk_text(text):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + CHUNK_SIZE

        chunk = words[start:end]

        chunks.append(" ".join(chunk))

        start += CHUNK_SIZE - OVERLAP

    return chunks

for file in FILES:

    with open(f"rag_data/{file}", "r", encoding="utf-8") as f:

        data = json.load(f)

    final_chunks = []

    for item in data:

        text = item["text"]

        chunks = chunk_text(text)

        for chunk in chunks:

            final_chunks.append({
                "text": chunk,
                "source": file
            })

    print(file, "=>", len(final_chunks))

    with open(
        f"chunked_data/{file}",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            final_chunks,
            f,
            ensure_ascii=False,
            indent=2
        )

print("CHUNKING DONE")