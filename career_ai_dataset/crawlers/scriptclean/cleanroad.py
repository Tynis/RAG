import os
import json
import re
from concurrent.futures import ProcessPoolExecutor

RAW_DIR = "dataraw/roadmaps/"
CLEAN_DIR = "dataclean/roadmaps/"
os.makedirs(CLEAN_DIR, exist_ok=True)

# 1. Từ khóa nhận diện bài viết lỗi, quảng cáo hoặc PR (Vứt bỏ nguyên file)
SKIP_KEYWORDS = [
    "{{ row.", "{{row.", "{{ tsp_result", # Lỗi lọt code Frontend
    "Top Point điểm thưởng", "Chương trình tri ân", "Gói tuyển dụng Top Job", # PR / Event
    "Hotline CSKH", "Zalo OA:" 
]

# 2. Từ khóa nhận diện "Đuôi rác" (Cắt bỏ phần dưới)
FOOTER_MARKERS = [
    "Bài viết có hữu ích đối với bạn?",
    "Chưa có đánh giá nào!",
    "[jetpack-related-posts]",
    "Có thể bạn cũng thích",
    "Leave a Reply",
    "Bình luận\n\nName *",
    "Glints là nền tảng tuyển dụng",
    "—————————\n\nTopCV for Business",
    "Tìm kiếm việc làm"
]

def is_invalid_roadmap(content: str) -> bool:
    """Kiểm tra xem bài viết có bị lỗi UI hoặc là bài PR không"""
    for kw in SKIP_KEYWORDS:
        if kw in content:
            return True
    return False

def extract_core_roadmap(text: str) -> str:
    """Gọt đầu và xén đuôi để lấy phần thân bài viết học thuật"""
    # --- CẮT ĐẦU (Header) ---
    # Tìm mốc bắt đầu thực sự của bài viết (Thường nằm sau Ngày đăng/Ngày cập nhật)
    match_start = re.search(r'(Ngày cập nhật: \d{2}/\d{2}/\d{4}|Ngày đăng: \d{2}/\d{2}/\d{4}.*?\n)', text)
    if match_start:
        text = text[match_start.end():]
    else:
        # Fallback: Xóa cục Menu định tuyến khổng lồ của Glints/TopCV
        text = re.sub(r'(?is)^.*?(Home » Hướng Nghiệp ».*?(\n\n|$))', '', text)
        text = re.sub(r'(?is)^.*?(Ứng Tuyển Việc Làm Từ Glints.*?Tài Nguyên Hữu Ích\n)', '', text)

    # --- XÉN ĐUÔI (Footer) ---
    for marker in FOOTER_MARKERS:
        if marker in text:
            text = text.split(marker)[0]

    # Dọn dẹp dòng trống thừa
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

def process_roadmap_file(filename: str) -> bool:
    raw_path = os.path.join(RAW_DIR, filename)
    try:
        with open(raw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content = data.get("content", "")
        title = data.get("title", "")
        url = data.get("url", "")
        source = data.get("source", "Roadmap")

        # Lọc file lỗi/PR
        if is_invalid_roadmap(content):
            return False

        # Gọt đầu xén đuôi lấy lõi tri thức
        clean_content = extract_core_roadmap(content)
        
        # Nếu phần lõi còn lại quá ngắn (< 500 ký tự) thì không đủ tiêu chuẩn làm Roadmap
        if len(clean_content) < 500:
            return False

        # Đóng gói JSON
        clean_data = {
            "title": title.strip() if title else "Không có tiêu đề",
            "content": clean_content,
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
    print(f"🚀 Bắt đầu khởi động máy Gọt đầu - Xén đuôi cho {total_files} file Roadmaps...")

    success_count = 0
    
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        results = executor.map(process_roadmap_file, files)
        
        for is_success in results:
            if is_success:
                success_count += 1
            
    print("-" * 50)
    print("✨ HOÀN TẤT LÀM SẠCH DỮ LIỆU ROADMAPS!")
    print(f"Tổng số file thô ban đầu: {total_files}")
    print(f"Số lượng Roadmap học thuật tinh khiết giữ lại: {success_count} (Đã lọc bỏ {total_files - success_count} bài rác/lỗi)")
    print(f"Dữ liệu lộ trình chuẩn mực đã nằm gọn tại: {CLEAN_DIR}")

if __name__ == "__main__":
    main()