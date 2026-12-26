import os
import json

INPUT_DIR = "dataclean/interviews/"
OUTPUT_FILE = "instruction_data/interview.json"
os.makedirs("instruction_data", exist_ok=True)

def build_interview_dataset():
    dataset = []
    if not os.path.exists(INPUT_DIR):
        print(f"❌ Không tìm thấy {INPUT_DIR}")
        return

    files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
    print(f"⏳ Đang xử lý {len(files)} file Interviews...")

    for filename in files:
        with open(os.path.join(INPUT_DIR, filename), 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                category = data.get("category", "")
                question = data.get("question", "")
                answer = data.get("answer", "")

                if not question or not answer: continue

                # Format chuẩn Instruction
                sample = {
                    "instruction": f"Bạn là một chuyên gia nhân sự. Hãy hướng dẫn ứng viên cách trả lời câu hỏi phỏng vấn sau (thuộc nhóm/chủ đề: {category}):",
                    "input": question,
                    "output": answer
                }
                dataset.append(sample)
            except Exception:
                pass

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"✨ Xong Task Interview! Đã tạo ra {len(dataset)} samples tại {OUTPUT_FILE}")

if __name__ == "__main__":
    build_interview_dataset()