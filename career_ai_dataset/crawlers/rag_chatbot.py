import warnings
warnings.filterwarnings("ignore")

import os
import faiss
import json

from sentence_transformers import SentenceTransformer
from transformers import pipeline

# =========================
# HUGGINGFACE CACHE
# =========================

cache_dir = "D:/XLNNTN/career_ai_dataset/huggingface_cache"

os.environ["HF_HOME"] = cache_dir
os.environ["TRANSFORMERS_CACHE"] = cache_dir
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

# =========================
# EMBEDDING MODEL
# =========================

embedding_model = SentenceTransformer(
    "intfloat/multilingual-e5-small"
)

# =========================
# LOAD FAISS INDEX
# =========================

index = faiss.read_index(
    "faiss_db/career_rag.index"
)

# =========================
# LOAD METADATA
# =========================

with open(
    "embeddings/metadata.json",
    "r",
    encoding="utf-8"
) as f:

    metadata = json.load(f)

# =========================
# LOAD QWEN MODEL
# =========================

generator = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-1.5B-Instruct",
    device_map="auto"
)

# REMOVE TRANSFORMERS WARNING
generator.model.generation_config.max_length = None

# =========================
# CHAT MEMORY
# =========================

conversation_history = []

# =========================
# RETRIEVE FUNCTION
# =========================

def retrieve(query, k=1):

    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    scores, indices = index.search(
        query_embedding,
        k
    )

    contexts = []

    for idx in indices[0]:

        contexts.append(
            metadata[idx]["text"][:500]
        )

    return "\n\n".join(contexts)

# =========================
# CHAT LOOP
# =========================

print("\n===== AI CAREER ASSISTANT =====")

while True:

    query = input("\nUser: ")

    if query.lower() == "exit":
        break

    # =========================
    # RETRIEVE CONTEXT
    # =========================

    context = retrieve(query)

    # =========================
    # BUILD HISTORY
    # =========================

    history_text = ""

    for chat in conversation_history[-3:]:

        history_text += f"""
User: {chat['user']}

Assistant: {chat['assistant']}
"""

    # =========================
    # BUILD PROMPT
    # =========================

    prompt = f"""
Bạn là AI Career Assistant.

Hãy nhớ lịch sử hội thoại
để trả lời tự nhiên và đúng ngữ cảnh.

Conversation History:
{history_text}

Retrieved Context:
{context}

Current Question:
{query}

Trả lời ngắn gọn bằng tiếng Việt:
"""

    # =========================
    # GENERATE
    # =========================

    response = generator(
        prompt,

        max_new_tokens=250,

        temperature=0.6,

        do_sample=True,

        return_full_text=False,

        pad_token_id=generator.tokenizer.eos_token_id
    )

    answer = response[0]["generated_text"]

    print("\n===== AI ANSWER =====\n")

    print(answer)

    # =========================
    # SAVE MEMORY
    # =========================

    conversation_history.append({

        "user": query,

        "assistant": answer
    })