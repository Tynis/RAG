import json
import matplotlib.pyplot as plt

# =========================
# FONT TIẾNG VIỆT
# =========================

plt.rcParams['font.family'] = 'Arial'

# =========================
# LOAD DATA
# =========================

with open(
    "rag_data/rag_data/clean_interview.json",
    "r",
    encoding="utf-8"
) as f:

    original_data = json.load(f)

with open(
    "chunked_data/chunked_data/clean_interview.json",
    "r",
    encoding="utf-8"
) as f:

    augmented_data = json.load(f)

# =========================
# FUNCTIONS
# =========================

def count_words(text):

    return len(text.split())

# =====================================================
# TRUNG BÌNH SỐ TỪ
# =====================================================

def get_average_words(dataset):

    total = 0

    for item in dataset:

        total += count_words(item["text"])

    return total / len(dataset)

# =====================================================
# MẪU NGẮN
# =====================================================

def count_short_samples(dataset):

    count = 0

    for item in dataset:

        if count_words(item["text"]) < 80:

            count += 1

    return count

# =====================================================
# MẪU DÀI
# =====================================================

def count_long_samples(dataset):

    count = 0

    for item in dataset:

        if count_words(item["text"]) > 150:

            count += 1

    return count

# =========================
# METRICS
# =========================

labels = [

    "Chưa làm giàu",
    "Đã làm giàu"
]

# =====================================================
# TỔNG SAMPLE
# =====================================================

sample_counts = [

    len(original_data),

    len(augmented_data)
]

# =====================================================
# TRUNG BÌNH TỪ
# =====================================================

avg_words = [

    get_average_words(original_data),

    get_average_words(augmented_data)
]

# =====================================================
# SAMPLE NGẮN
# =====================================================

short_samples = [

    count_short_samples(original_data),

    count_short_samples(augmented_data)
]

# =====================================================
# SAMPLE DÀI
# =====================================================

long_samples = [

    count_long_samples(original_data),

    count_long_samples(augmented_data)
]

# =========================
# VISUALIZATION
# =========================

fig, axs = plt.subplots(

    2,
    2,

    figsize=(15, 10)
)

# =====================================================
# CHART 1
# =====================================================

axs[0,0].bar(

    labels,

    sample_counts
)

axs[0,0].set_title(

    "Tổng số mẫu dữ liệu"
)

axs[0,0].set_ylabel(

    "Số lượng"
)

# VALUE LABELS
for i, v in enumerate(sample_counts):

    axs[0,0].text(

        i,
        v + 10,
        str(v),

        ha='center'
    )

# =====================================================
# CHART 2
# =====================================================

axs[0,1].bar(

    labels,

    avg_words
)

axs[0,1].set_title(

    "Trung bình số từ mỗi mẫu"
)

axs[0,1].set_ylabel(

    "Số từ"
)

# VALUE LABELS
for i, v in enumerate(avg_words):

    axs[0,1].text(

        i,
        v + 1,
        f"{v:.2f}",

        ha='center'
    )

# =====================================================
# CHART 3
# =====================================================

axs[1,0].bar(

    labels,

    short_samples
)

axs[1,0].set_title(

    "Số mẫu hội thoại ngắn"
)

axs[1,0].set_ylabel(

    "Số lượng"
)

# VALUE LABELS
for i, v in enumerate(short_samples):

    axs[1,0].text(

        i,
        v + 5,
        str(v),

        ha='center'
    )

# =====================================================
# CHART 4
# =====================================================

axs[1,1].bar(

    labels,

    long_samples
)

axs[1,1].set_title(

    "Số mẫu dữ liệu dài"
)

axs[1,1].set_ylabel(

    "Số lượng"
)

# VALUE LABELS
for i, v in enumerate(long_samples):

    axs[1,1].text(

        i,
        v + 5,
        str(v),

        ha='center'
    )

# =========================
# FINAL
# =========================

plt.tight_layout()

# SAVE IMAGE
plt.savefig(

    "interview_compare.png",

    dpi=300,

    bbox_inches="tight"
)

plt.show()