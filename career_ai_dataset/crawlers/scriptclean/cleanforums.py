import os
import json
import re
from concurrent.futures import ProcessPoolExecutor

RAW_DIR = "dataraw/forums/"
CLEAN_DIR = "dataclean/forums/"
os.makedirs(CLEAN_DIR, exist_ok=True)

def clean_post_content(text: str) -> str:
    """Làm sạch bài viết gốc (OP - Original Post)"""
    # 1. Chặt bỏ cục Header (User, Date...) bằng cách lấy toàn bộ text nằm sau mốc "#1\n"
    if "\n#1\n" in text:
        text = text.split("\n#1\n")[-1]
    
    # 2. Cắt phăng cục Footer (Reactions, Last edited)
    text = re.sub(r'Reactions:.*', '', text, flags=re.DOTALL)
    text = re.sub(r'Last edited:.*', '', text, flags=re.IGNORECASE)
    
    # 3. Dọn dẹp dòng trống
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

def clean_comment_content(text: str) -> str:
    """Làm sạch bình luận của thành viên"""
    # 1. Xóa chữ ký ứng dụng điện thoại (vd: via theNEXTvoz for iPhone/Android)
    text = re.sub(r'(?i)via theNEXTvoz for [a-zA-Z0-9]+', '', text)
    
    # 2. Xóa tiêu đề của các đoạn trích dẫn (vd: "Thuc95 said:\n")
    text = re.sub(r'[a-zA-Z0-9_-]+ said:\n', '', text)
    
    # 3. Xóa các link URL dư thừa trong comment
    text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\(\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
    
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

def process_forum_file(filename: str) -> bool:
    """Xử lý độc lập cho từng file Forum"""
    raw_path = os.path.join(RAW_DIR, filename)
    try:
        with open(raw_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        title = data.get("post_title", "")
        post_content = data.get("post_content", "")
        comment = data.get("comment", "")
        url = data.get("url", "")
        source = data.get("source", "Forum")

        # Màng 1: Làm sạch tách biệt ngữ cảnh (Bài đăng) và Câu trả lời (Comment)
        clean_op = clean_post_content(post_content)
        clean_cmt = clean_comment_content(comment)

        # Màng 2: Bộ lọc chất lượng (Bỏ comment < 15 ký tự hoặc bài gốc < 20 ký tự)
        if len(clean_cmt) < 15 or len(clean_op) < 20:
            return False

        # Màng 3: Đóng gói lại form chuẩn
        clean_data = {
            "title": title.strip(),
            "context": clean_op, # Đổi tên post_content thành context cho mô hình dễ hiểu
            "comment": clean_cmt,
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
    print(f"🚀 Bắt đầu khởi động máy giặt đa luồng cho {total_files} file Forums...")

    success_count = 0
    
    # Bung hết sức mạnh CPU để chạy song song 29.000 file
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as executor:
        results = executor.map(process_forum_file, files)
        
        for is_success in results:
            if is_success:
                success_count += 1
            
    print("-" * 50)
    print("✨ HOÀN TẤT LÀM SẠCH DỮ LIỆU FORUMS!")
    print(f"Tổng số file thô ban đầu: {total_files}")
    print(f"Số lượng comment chất lượng giữ lại: {success_count} (Đã lọc bỏ {total_files - success_count} comment rác/quá ngắn)")
    print(f"Dữ liệu sạch bong kin kít đã nằm tại: {CLEAN_DIR}")

if __name__ == "__main__":
    main()