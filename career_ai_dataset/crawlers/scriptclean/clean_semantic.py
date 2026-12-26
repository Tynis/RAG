import json
import os

FILES = [
    "clean_interview.json",
    "clean_job_matching.json",
    "clean_roadmap.json",
    "clean_career_advice.json"
]

os.makedirs("rag_data", exist_ok=True)

for file in FILES:

    with open(f"clean_data/{file}", "r", encoding="utf-8") as f:
        data = json.load(f)

    cleaned = []

    for item in data:

        instruction = item.get("instruction", "")
        input_text = item.get("input", "")
        output = item.get("output", "")

        text = f"""
Instruction:
{instruction}

Input:
{input_text}

Output:
{output}
"""

        # remove quá ngắn
        if len(text.split()) < 15:
            continue

        cleaned.append({
            "text": text,
            "source": file
        })

    print(file, "=>", len(cleaned))

    with open(
        f"rag_data/{file}",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            cleaned,
            f,
            ensure_ascii=False,
            indent=2
        )

print("CLEAN DONE")