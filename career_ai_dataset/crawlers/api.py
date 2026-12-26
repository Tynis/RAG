import warnings
warnings.filterwarnings("ignore")

import os
import faiss
import json

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from sentence_transformers import SentenceTransformer
from transformers import pipeline

# =========================
# HUGGINGFACE CACHE
# =========================

cache_dir = "./huggingface_cache"

os.environ["HF_HOME"] = cache_dir
os.environ["TRANSFORMERS_CACHE"] = cache_dir
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

# =========================
# FASTAPI
# =========================

app = FastAPI()

# =========================
# CORS
# =========================

app.add_middleware(
    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)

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

# REMOVE WARNING
generator.model.generation_config.max_length = 4096

# =========================
# MEMORY
# =========================

conversation_history = []

# =========================
# REQUEST MODEL
# =========================

class ChatRequest(BaseModel):

    message: str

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
# API ROUTE
# =========================

@app.post("/chat")

def chat(request: ChatRequest):

    query = request.message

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
    # PROMPT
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

        do_sample=True,
        temperature=0.5,

        return_full_text=False,

        pad_token_id=generator.tokenizer.eos_token_id
    )

    answer = response[0]["generated_text"]

    # =========================
    # SAVE MEMORY
    # =========================

    conversation_history.append({

        "user": query,

        "assistant": answer
    })

    # =========================
    # RETURN JSON
    # =========================

    return {

        "response": answer
    }