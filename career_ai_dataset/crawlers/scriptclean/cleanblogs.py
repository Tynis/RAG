import os
import json
import re
from concurrent.futures import ProcessPoolExecutor

RAW_DIR = "dataraw/blogs/"
CLEAN_DIR = "dataclean/blogs/"
os.makedirs(CLEAN_DIR, exist_ok=True)

# Màng lọc nhận diện phần "đuôi rác" thường xuất hiện ở cuối các bài Blog công nghệ
FOOTER_SIGNATURES = [
    "Tài liệu tham khảo",
    "Tài Liệu Tham Khảo",
    "Tham khảo thêm tại",
    "Nguồn bài viết:",
    "Bài viết gốc:",
    "VNTechies Dev Blog",
    "Anh chị em hãy follow",
    "License\n",
    "Bản quyền thuộc về",
    "Xem thêm các bài viết",
    "Đừng quên like và share"
]

def clean_blog_content(text: str) -> str:
    """Xén bỏ phần đuôi quảng cáo/tài liệu và chuẩn hóa văn bản"""
    # 1. Chặt đứt phần đuôi nếu chạm phải các từ khóa nhận diện Footer
    for sig in FOOTER_SIGNATURES:
        if sig in text:
            # Tách chuỗi và chỉ lấy phần thân bài viết nằm phía trên từ khóa
            text = text.split(sig)[0]
            
    # 2. Dọn dẹp các dòng trống liên tiếp do quá trình cào để lại
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # 3. Xóa các link URL rác rải rác trong bài (tùy chọn, giúp mô hình không học URL vô nghĩa)
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    return text.strip()

def process_blog_file(filename: str) -> bool:
    """Hàm xử lý độc lập cho từng file Blog"""
    raw_path = os.path.join(RAW_DIR, filename)
    try:
        with open(raw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content = data.get("content", "")
        title = data.get("title", "")
        url = data.get("url", "")
        source = data.get("source", "Blog")

        # Màng lọc 1: Loại bỏ các bài viết quá ngắn (dưới 500 ký tự) vì thiếu ngữ nghĩa
        if len(content.strip()) < 500:
            return False 

        # Màng lọc 2: Tiến hành xén đuôi và dọn dẹp
        clean_content = clean_blog_content(content)
        
        # Kiểm tra lại độ dài sau khi xén rác
        if len(clean_content) < 300:
            return False

        # Màng lọc 3: Đóng gói lại chuẩn form JSON
        clean_data = {
            "title": title.strip() if title else "Không có tiêu đề", # Có file bị mất title lúc cào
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
    print(f"🚀 Bắt đầu khởi động máy lọc rác (Xén đuôi) cho {total_files} file Blogs...")

    success_count = 0
    
    # Kích hoạt ép xung toàn bộ số Core của CPU để chạy song song
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        results = executor.map(process_blog_file, files)
        
        for is_success in results:
            if is_success:
                success_count += 1
            
    print("-" * 50)
    print("✨ HOÀN TẤT LÀM SẠCH DỮ LIỆU BLOG!")
    print(f"Tổng số file thô ban đầu: {total_files}")
    print(f"Số file Blog tinh khiết giữ lại: {success_count} (Đã loại bỏ {total_files - success_count} bài viết quá ngắn hoặc lỗi)")
    print(f"Dữ liệu sạch đã xuất ra tại: {CLEAN_DIR}")

if __name__ == "__main__":
    main()