import json
import os

INPUT_FILE = "filtered_data/it_career_dataset.json"

OUTPUT_FILE = "filtered_data/it_career_clean.json"

# BAD WORDS
BAD_PATTERNS = [
    "xin review",
    "ké",
    "hóng",
    "up",
    "same",
    "ib",
    "ai biết",
    "tôi cũng",
    "pass chưa",
    "cv chưa",
    "cho em xin",
    "review với",
    "Senior Member",
    "Junior Member",
    "#1",
    "#2",
    "#3",
    "#4",
]

with open(
    INPUT_FILE,
    "r",
    encoding="utf-8"
) as f:

    data = json.load(f)

cleaned = []
seen = set()

for item in data:

    instruction = item.get(
        "instruction",
        ""
    ).strip()

    input_text = item.get(
        "input",
        ""
    ).strip()

    output = item.get(
        "output",
        ""
    ).strip()

    # TOO SHORT
    if len(output) < 120:
        continue

    # SAME INPUT OUTPUT
    if output.lower() == input_text.lower():
        continue

    # BAD PATTERN
    lower_output = output.lower()

    bad = False

    for p in BAD_PATTERNS:

        if p.lower() in lower_output:
            bad = True
            break

    if bad:
        continue

    # DUPLICATE
    key = (
        instruction[:100] +
        input_text[:200] +
        output[:200]
    )

    if key in seen:
        continue

    seen.add(key)

    cleaned.append({
        "instruction": instruction,
        "input": input_text,
        "output": output
    })

print("ORIGINAL:", len(data))
print("CLEANED:", len(cleaned))

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        cleaned,
        f,
        ensure_ascii=False,
        indent=2
    )

print("DONE")