import os
import json
import matplotlib.pyplot as plt
from collections import Counter
import numpy as np

# =========================
# ĐƯỜNG DẪN DỮ LIỆU
# =========================

DATA_PATH = "dataraw"

folders = [
    "blogs",
    "forums",
    "interviews",
    "jobs",
    "roadmaps"
]

# =========================
# LƯU TRỮ THỐNG KÊ
# =========================

file_counts = {}

record_counts = {}

avg_text_lengths = {}

source_counts = {}

# =========================
# ĐỌC DỮ LIỆU
# =========================

for folder in folders:

    folder_path = os.path.join(DATA_PATH, folder)

    files = os.listdir(folder_path)

    json_files = [
        f for f in files
        if f.endswith(".json")
    ]

    # =========================
    # ĐẾM SỐ FILE
    # =========================

    file_counts[folder] = len(json_files)

    # =========================
    # THỐNG KÊ KHÁC
    # =========================

    total_records = 0

    total_length = 0

    sources = []

    for file in json_files:

        file_path = os.path.join(
            folder_path,
            file
        )

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as f:

                data = json.load(f)

            # =========================
            # NẾU LÀ OBJECT ĐƠN
            # =========================

            if isinstance(data, dict):

                data = [data]

            total_records += len(data)

            for item in data:

                # =========================
                # ĐỘ DÀI VĂN BẢN
                # =========================

                text = ""

                if "content" in item:

                    text = item["content"]

                elif "post_content" in item:

                    text = item["post_content"]

                elif "question" in item:

                    text = item["question"]

                total_length += len(text)

                # =========================
                # NGUỒN DỮ LIỆU
                # =========================

                if "source" in item:

                    sources.append(item["source"])

        except:

            continue

    record_counts[folder] = total_records

    # =========================
    # ĐỘ DÀI TRUNG BÌNH
    # =========================

    if total_records > 0:

        avg_text_lengths[folder] = (

            total_length / total_records

        )

    else:

        avg_text_lengths[folder] = 0

    # =========================
    # ĐẾM SỐ NGUỒN
    # =========================

    source_counts[folder] = len(set(sources))

# =========================
# ĐỔI TÊN HIỂN THỊ TIẾNG VIỆT
# =========================

label_map = {
    "blogs": "Blogs",
    "forums": "forums",
    "interviews": "interviews",
    "jobs": "Jobs",
    "roadmaps": "Roadmaps"
}

# =========================
# VISUALIZATION
# =========================

plt.figure(figsize=(18, 12))

# =====================================================
# BIỂU ĐỒ 1 - SỐ LƯỢNG FILE JSON
# =====================================================

plt.subplot(2, 2, 1)

plt.bar(
    [label_map[k] for k in file_counts.keys()],
    file_counts.values()
)

plt.title("Số lượng file JSON")

plt.xlabel("Loại dữ liệu")

plt.ylabel("Số lượng file")

# HIỂN THỊ GIÁ TRỊ
for i, v in enumerate(file_counts.values()):

    plt.text(i, v + 1, str(v), ha='center')

# =====================================================
# BIỂU ĐỒ 2 - SỐ LƯỢNG RECORD
# =====================================================

plt.subplot(2, 2, 2)

plt.bar(
    [label_map[k] for k in record_counts.keys()],
    record_counts.values()
)

plt.title("Số lượng dữ liệu")

plt.xlabel("Loại dữ liệu")

plt.ylabel("Tổng số records")

# HIỂN THỊ GIÁ TRỊ
for i, v in enumerate(record_counts.values()):

    plt.text(i, v + 1, str(v), ha='center')

# =====================================================
# BIỂU ĐỒ 3 - ĐỘ DÀI VĂN BẢN TRUNG BÌNH
# =====================================================

plt.subplot(2, 2, 3)

plt.bar(
    [label_map[k] for k in avg_text_lengths.keys()],
    avg_text_lengths.values()
)

plt.title("Độ dài văn bản trung bình")

plt.xlabel("Loại dữ liệu")

plt.ylabel("Số ký tự trung bình")

# HIỂN THỊ GIÁ TRỊ
for i, v in enumerate(avg_text_lengths.values()):

    plt.text(i, v + 1, f"{v:.0f}", ha='center')

# =====================================================
# BIỂU ĐỒ 4 - SỐ LƯỢNG NGUỒN DỮ LIỆU
# =====================================================

plt.subplot(2, 2, 4)

plt.bar(
    [label_map[k] for k in source_counts.keys()],
    source_counts.values()
)

plt.title("Số lượng nguồn dữ liệu")

plt.xlabel("Loại dữ liệu")

plt.ylabel("Số nguồn khác nhau")

# HIỂN THỊ GIÁ TRỊ
for i, v in enumerate(source_counts.values()):

    plt.text(i, v + 0.1, str(v), ha='center')

# =========================
# CÀI ĐẶT CUỐI
# =========================

plt.tight_layout()

plt.show()