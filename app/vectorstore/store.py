import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.dimension = 384
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []

    def add(self, text: str, meta: dict):
        vector = self.model.encode([text])
        self.index.add(np.array(vector).astype("float32"))
        self.metadata.append(meta)

    def search(self, text: str, k: int = 3):
        if self.index.ntotal == 0:
            return []

        vector = self.model.encode([text])
        distances, indices = self.index.search(
            np.array(vector).astype("float32"), k
        )

        results = []
        for idx in indices[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])

        return results
