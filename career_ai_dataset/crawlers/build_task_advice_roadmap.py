import os
import json
import random

CLEAN_DIRS = {
    "forums": "dataclean/forums/",
    "blogs": "dataclean/blogs/",
    "roadmaps": "dataclean/roadmaps/"
}

OUT_ADVICE = "instruction_data/career_advice.json"
OUT_ROADMAP = "instruction_data/roadmap.json"

def build_career_advice():
    dataset = []
    
    # 1. Bóc tách Forums -> Dữ liệu tư vấn thực tế (Real experience QA)
    if os.path.exists(CLEAN_DIRS["forums"]):
        files = [f for f in os.listdir(CLEAN_DIRS["forums"]) if f.endswith('.json')]
        print(f"⏳ Đang trích xuất {len(files)} file Forums thành dữ liệu Career Advice...")
        for filename in files:
            with open(os.path.join(CLEAN_DIRS["forums"], filename), 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    title = data.get("title", "")
                    context = data.get("context", "")
                    comment = data.get("comment", "")
                    
                    if not context or not comment: continue
                    
                    sample = {
                        "instruction": "Tôi đang gặp vấn đề và cần lời khuyên về sự nghiệp. Hãy tư vấn giúp tôi dựa trên tình huống sau:",
                        "input": f"Chủ đề: {title}\nChi tiết: {context}",
                        "output": comment
                    }
                    dataset.append(sample)
                except Exception: pass

    # 2. Bóc tách Blogs -> Dữ liệu kiến thức ngành nghề (Career Knowledge)
    if os.path.exists(CLEAN_DIRS["blogs"]):
        files = [f for f in os.listdir(CLEAN_DIRS["blogs"]) if f.endswith('.json')]
        print(f"⏳ Đang trích xuất {len(files)} file Blogs thành dữ liệu Career Advice...")
        for filename in files:
            with open(os.path.join(CLEAN_DIRS["blogs"], filename), 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    title = data.get("title", "")
                    content = data.get("content", "")
                    
                    if not title or not content: continue
                    
                    instructions = [
                        f"Hãy chia sẻ kiến thức chuyên môn về chủ đề: {title}",
                        f"Tôi muốn tìm hiểu về '{title}'. Bạn hãy giải thích chi tiết nhé.",
                        f"Đóng vai một chuyên gia hướng nghiệp, hãy viết một bài chia sẻ về: {title}"
                    ]
                    
                    sample = {
                        "instruction": random.choice(instructions),
                        "input": "",
                        "output": content
                    }
                    dataset.append(sample)
                except Exception: pass

    # Lưu file Career Advice
    with open(OUT_ADVICE, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    print(f"✨ Xong Task Career Advice! Tổng cộng {len(dataset)} samples đã lưu tại {OUT_ADVICE}")

def build_roadmap_task():
    dataset = []
    if os.path.exists(CLEAN_DIRS["roadmaps"]):
        files = [f for f in os.listdir(CLEAN_DIRS["roadmaps"]) if f.endswith('.json')]
        print(f"⏳ Đang trích xuất {len(files)} file Roadmaps thành dữ liệu Lộ trình...")
        for filename in files:
            with open(os.path.join(CLEAN_DIRS["roadmaps"], filename), 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                    title = data.get("title", "")
                    content = data.get("content", "")
                    
                    if not title or not content: continue
                    
                    instructions = [
                        f"Hãy vạch ra lộ trình phát triển hoặc định hướng chi tiết cho: {title}",
                        f"Tôi muốn biết lộ trình thăng tiến cho '{title}'. Bạn tư vấn giúp tôi nhé.",
                        f"Làm thế nào để phát triển sự nghiệp với định hướng: {title}?"
                    ]
                    
                    sample = {
                        "instruction": random.choice(instructions),
                        "input": "",
                        "output": content
                    }
                    dataset.append(sample)
                except Exception: pass

    # Lưu file Roadmap
    with open(OUT_ROADMAP, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=2)
    print(f"✨ Xong Task Roadmap! Tổng cộng {len(dataset)} samples đã lưu tại {OUT_ROADMAP}")

def main():
    print("🚀 BẮT ĐẦU XỬ LÝ 3 MỎ DỮ LIỆU CUỐI CÙNG...")
    os.makedirs("instruction_data", exist_ok=True)
    build_career_advice()
    build_roadmap_task()
    print("-" * 50)
    print("🎉 CHÚC MỪNG! BẠN ĐÃ HOÀN THÀNH TOÀN BỘ DATASET ENGINEERING!")

if __name__ == "__main__":
    main()