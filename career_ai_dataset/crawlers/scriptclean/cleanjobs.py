import os
import json
import re
from concurrent.futures import ProcessPoolExecutor

# Đường dẫn thư mục
RAW_DIR = "dataraw/jobs/"
CLEAN_DIR = "dataclean/jobs/"
os.makedirs(CLEAN_DIR, exist_ok=True)

# Màng lọc 1: Các từ khóa nhận diện file bị lỗi hoặc trang danh mục
GARBAGE_KEYWORDS = [
    "việc làm theo tiêu chí phụ", 
    "việc làm tại", 
    "Sắp xếp theo", 
    "Việc làm được tìm kiếm nhiều nhất"
]

def is_garbage(content: str) -> bool:
    """Kiểm tra xem nội dung có phải là rác/trang danh mục không"""
    content_low = content.lower()
    for kw in GARBAGE_KEYWORDS:
        if kw.lower() in content_low:
            return True
    return False

def clean_text(text: str) -> str:
    """Xóa các dòng trống thừa và ký tự đặc biệt rác"""
    # Xóa các dòng trống liên tiếp
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

def extract_core_jd(text: str) -> str:
    """Màng lọc 2: Bóc tách chính xác phần lõi JD, bỏ qua Header và Footer của Website"""
    # Tìm kiếm phần lõi nằm giữa các tiêu đề JD quen thuộc và phần footer
    pattern = r'(Mô tả công việc|Job description|Chi tiết công việc|Your skills and experience)(.*?)(Về công ty|Thông tin liên hệ|More jobs for you|Gửi tôi việc làm tương tự|Phúc lợi|Về CareerLink|Company type)'
    match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
    
    if match:
        return clean_text(match.group(2))
    
    # Nếu không tìm thấy form mẫu, lấy phần giữa của văn bản làm giải pháp dự phòng
    lines = text.split('\n')
    if len(lines) > 20:
        # Bỏ 15 dòng đầu (thường là Header) và 15 dòng cuối (thường là Footer)
        return clean_text('\n'.join(lines[15:-15]))
    return clean_text(text)

def process_file(filename: str) -> bool:
    """Hàm xử lý cho từng file độc lập"""
    raw_path = os.path.join(RAW_DIR, filename)
    try:
        with open(raw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content = data.get("content", "")
        url = data.get("url", "")

        # 1. Trượt màng lọc rác hoặc nội dung quá ngắn
        if len(content) < 300 or is_garbage(content):
            return False 

        # 2. Rút trích lõi
        core_content = extract_core_jd(content)
        
        # Nếu phần lõi rút ra quá ngắn (lỗi cấu trúc web), cũng vứt bỏ
        if len(core_content) < 150:
            return False

        # 3. Đóng gói lại JSON sạch
        clean_data = {
            "url": url,
            "content": core_content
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
    print(f"🚀 Bắt đầu khởi động máy nghiền rác cho {total_files} file JDs...")

    success_count = 0
    
    # Màng 3: Kích hoạt xử lý đa tiến trình (Multi-processing) để tận dụng tối đa CPU
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        # Map toàn bộ file vào hàm xử lý
        results = executor.map(process_file, files)
        
        for is_success in results:
            if is_success:
                success_count += 1
                
            # In tiến độ mượt mà
            processed = success_count + (total_files - len(list(results))) if hasattr(results, '__len__') else 0 # Mock progress logic
            
    print("-" * 50)
    print("✨ HOÀN TẤT LÀM SẠCH DỮ LIỆU JOB!")
    print(f"Tổng số file thô ban đầu: {total_files}")
    print(f"Số file JD xịn giữ lại: {success_count} (Đã bị loại bỏ {total_files - success_count} file rác)")
    print(f"Dữ liệu sạch đã sẵn sàng tại: {CLEAN_DIR}")

if __name__ == "__main__":
    main()