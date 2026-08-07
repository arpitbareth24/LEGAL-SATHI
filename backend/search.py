from sentence_transformers import SentenceTransformer
import numpy as np

# Multilingual model: understands Hindi (and 50+ other languages) well
# enough to match a Hindi case description against this English-language
# legal dataset, by placing both languages in the same embedding space.
model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

class LegalSearch:
    def __init__(self, data):
        self.data = data
        self.texts = [
            f"{item['act_name']} {item['section']} {item['title']} {item['description']}"
            for item in data
        ]
        self.embeddings = model.encode(self.texts)
        # Normalize so the dot product below is true cosine similarity.
        self.embeddings = self.embeddings / np.linalg.norm(self.embeddings, axis=1, keepdims=True)

    def search(self, query, top_k=3):
        query_embedding = model.encode([query])[0]
        query_embedding = query_embedding / np.linalg.norm(query_embedding)

        similarities = np.dot(self.embeddings, query_embedding)

        top_indices = np.argsort(similarities)[-top_k:][::-1]

        return [self.data[i] for i in top_indices]