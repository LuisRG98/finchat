# app/vectorstore/embeddings.py

import os
import time
from typing import List

PROVIDER = os.getenv("EMBEDDINGS_PROVIDER", "local")

# =========================
# LOCAL (DEV)
# =========================
if PROVIDER == "local":
    from sentence_transformers import SentenceTransformer

    _model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed_texts(texts: List[str]) -> List[List[float]]:
        return _model.encode(texts).tolist()

# =========================
# GEMINI (PROD)
# =========================
elif PROVIDER == "gemini":
    from google import genai
    from google.genai.errors import ClientError

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    MODEL = "embedding-001"

    def embed_texts(texts: List[str]) -> List[List[float]]:
        try:
            response = client.models.embed_content(
                model=MODEL,
                contents=texts
            )
            return [e.values for e in response.embeddings]

        except ClientError as e:
            if e.status_code == 429:
                time.sleep(15)
                return embed_texts(texts)
            raise

else:
    raise RuntimeError(f"Unknown EMBEDDINGS_PROVIDER: {PROVIDER}")
