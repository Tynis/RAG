import os
import json
import re
import random

INPUT_DIR = "dataclean/jobs/"
OUTPUT_FILE = "instruction_data/job_matching.json"

# Các mẫu câu hỏi giả lập để AI học cách đa dạng hóa đầu vào
INSTRUCTION_TEMPLATES = [
    "Dựa vào mô tả công việc sau, hãy tóm tắt những kỹ năng và yêu cầu quan trọng nhất mà ứng viên cần có.",
    "Tôi đang muốn ứng tuyển công việc có nội dung như bên dưới. Hãy liệt kê giúp tôi các yêu cầu của vị trí này.",
    "Hãy đóng vai chuyên gia tuyển dụng, phân tích đoạn mô tả công việc sau và trích xuất ra các yêu cầu kinh nghiệm cần thiết."
]

def extract_requirements(text):
    """Sử dụng Regex để tìm đoạn văn bản nói về Yêu cầu / Kỹ năng"""
    # Tìm kiếm các tiêu đề phổ biến chỉ phần yêu cầu trong JD
    pattern = r'(?i)(Yêu cầu công việc|Kỹ năng yêu cầu|Yêu cầu ứng viên|Yêu cầu khác|Job requirements|Requirements|Your skills and experience)(.*?)(Quyền lợi|Phúc lợi|Thông tin liên hệ|Why you\'ll love working here|$)'
    match = re.search(pattern, text, re.DOTALL)
    
    if match:
        req_text = match.group(2).strip()
        # Nếu đoạn bóc ra có nội dung thực tế (dài hơn 50 ký tự)
        if len(req_text) > 50:
            return req_text
    return None

def build_job_dataset():
    dataset = []
    if not os.path.exists(INPUT_DIR):
        return

    files = [f for f in os.listdir(INPUT_DIR) if f.endswith('.json')]
    print(f"⏳ Đang đào bới {len(files)} file Jobs để tìm kỹ năng (có thể mất vài chục giây)...")

    for filename in files:
        with open(os.path.join(INPUT_DIR, filename), 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                content = data.get("content", "")
                
                # Bóc tách lõi yêu cầu
                requirements = extract_requirements(content)
                if not requirements: continue

                # Tạo sample chuẩn Instruction
                sample = {
                    "instruction": random.choice(INSTRUCTION_TEMPLATES),
                    "input": content[:1000] + "..." if len(content) > 1000 else content, # Rút gọn input tránh tràn context
                    "output": requirements
                }
                dataset.append(sample)
                
            except Exception:
                pass

    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    
    print(f"✨ Xong Task Job Matching! Ép ra được {len(dataset)} samples siêu chất lượng tại {OUTPUT_FILE}")

if __name__ == "__main__":
    build_job_dataset()