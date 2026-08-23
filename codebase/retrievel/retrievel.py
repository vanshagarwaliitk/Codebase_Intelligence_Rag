import numpy as np
from sentence_transformers import SentenceTransformer


class Retriever:

    def __init__(self, chunks, embeddings):
        self.chunks = chunks
        self.embeddings = embeddings
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def cosine_similarity(self, a, b):
        return np.dot(a, b) / (
            np.linalg.norm(a) * np.linalg.norm(b)
        )

    def search(self, query, top_k=5):

        query_embedding = self.model.encode(query)

        scores = []

        for i in range(len(self.embeddings)):

            score = self.cosine_similarity(
                query_embedding,
                self.embeddings[i]
            )

            scores.append((score, i))

        scores.sort(reverse=True)

        results = []

        for score, idx in scores[:top_k]:

            results.append({
                "score": float(score),
                "chunk": self.chunks[idx]
            })

        return results