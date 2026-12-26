import json
import os
import re

# Đường dẫn tại local
INPUT_DIR = "./instruction_data/"
OUTPUT_DIR = "./clean_data/"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def clean_text(text):
    if not text: return ""
    # Regex dọn dẹp các dòng rác forum
    text = re.sub(r"^[A-Za-z0-9_]+\nSenior Member\n.*\n#\d+", "", text, flags=re.MULTILINE)
    text = re.sub(r"Reactions:.*", "", text)
    return text.replace("Xoá", "").replace("Cảm ơn", "").strip()

files = ["interview.json", "job_matching.json", "roadmap.json", "career_advice.json"]

for f in files:
    input_path = os.path.join(INPUT_DIR, f)
    if not os.path.exists(input_path): continue
    
    with open(input_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    
    clean_items = []
    for item in data:
        if len(item.get('output', '')) > 10:
            item['output'] = clean_text(item['output'])
            clean_items.append(item)
    
    with open(os.path.join(OUTPUT_DIR, f"clean_{f}"), 'w', encoding='utf-8') as f_out:
        json.dump(clean_items, f_out, ensure_ascii=False, indent=2)
    print(f"✅ Đã dọn xong: clean_{f}")