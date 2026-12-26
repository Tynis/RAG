import os
import json
import re
from concurrent.futures import ProcessPoolExecutor

RAW_DIR = "dataraw/interviews/"
CLEAN_DIR = "dataclean/interviews/"
os.makedirs(CLEAN_DIR, exist_ok=True)

def clean_interview_answer(text: str) -> str:
    """Gọt giũa câu trả lời: Xóa rác điều hướng và các câu lửng lơ"""
    # 1. Chém bay các dòng "Đọc thêm:", "Xem thêm:", "Tham khảo:" thường nằm ở cuối
    text = re.sub(r'(?i)(Đọc thêm|Xem thêm|Tham khảo thêm|Bài viết liên quan|Nguồn):.*', '', text)
    text = text.strip()
    
    # 2. Xử lý câu đuôi lửng lơ (VD: rớt code block nên chỉ còn chữ "Ví dụ:")
    if text.endswith("Ví dụ:") or text.endswith("như sau:") or text.endswith("dưới đây:"):
        last_newline = text.rfind('\n')
        if last_newline != -1:
            # Cắt bỏ dòng cuối cùng chứa từ lửng lơ
            text = text[:last_newline].strip()
        else:
            # Nếu cả câu trả lời chỉ có mỗi dòng đó thì xóa cụm từ đó đi
            text = re.sub(r'(?i)(Ví dụ:|như sau:|dưới đây:)$', '', text).strip()
            
    # 3. Dọn dẹp dòng trống
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text

def process_interview_file(filename: str) -> bool:
    """Xử lý làm sạch độc lập cho từng file Interview"""
    raw_path = os.path.join(RAW_DIR, filename)
    try:
        with open(raw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        category = data.get("category", "")
        question = data.get("question", "")
        answer = data.get("answer", "")
        url = data.get("url", "")
        source = data.get("source", "Interview Guide")

        # Màng 1: Lọc bỏ file lỗi, câu hỏi quá ngắn hoặc câu trả lời rỗng
        if len(question.strip()) < 5 or len(answer.strip()) < 20:
            return False

        # Màng 2: Gọt giũa câu trả lời
        clean_ans = clean_interview_answer(answer)
        
        if len(clean_ans) < 20:
            return False

        # Màng 3: Đóng gói lại chuẩn form JSON
        clean_data = {
            "category": category.strip(),
            "question": question.strip(),
            "answer": clean_ans,
            "url": url,
            "source": source
        }

        clean_path = os.path.join(CLEAN_DIR, filename)
        with open(clean_path, 'w', encoding='utf-8') as f:
            json.dump(clean_data, f, ensure_ascii=False, indent=2)
            
        return True
    except Exception:
        return False

def main():
    if not os.path.exists(RAW_DIR):
        print(f"❌ Không tìm thấy thư mục {RAW_DIR}")
        return

    files = [f for f in os.listdir(RAW_DIR) if f.endswith('.json')]
    total_files = len(files)
    print(f"🚀 Bắt đầu khởi động máy gọt giũa cho {total_files} file Interviews...")

    success_count = 0
    
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        results = executor.map(process_interview_file, files)
        
        for is_success in results:
            if is_success:
                success_count += 1
            
    print("-" * 50)
    print("✨ HOÀN TẤT LÀM SẠCH DỮ LIỆU INTERVIEWS!")
    print(f"Tổng số file thô ban đầu: {total_files}")
    print(f"Số lượng Q&A chất lượng giữ lại: {success_count} (Đã lọc bỏ {total_files - success_count} cặp lỗi)")
    print(f"Dữ liệu Q&A không tì vết đã sẵn sàng tại: {CLEAN_DIR}")

if __name__ == "__main__":
    main()