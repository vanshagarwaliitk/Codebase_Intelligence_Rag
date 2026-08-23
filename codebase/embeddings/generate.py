import json
import numpy as np
with open("/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus3.json","r") as f:
    chunks = json.load(f)

# print(len(chunks))
# print(chunks[0])

texts =[]

for chunk in chunks:
    texts.append(chunk["text"])

# print(texts[0])

from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

embeddings = model.encode(texts,
                          batch_size=32,
                          show_progress_bar=True)

print(embeddings.shape)
np.save("embeddings3.npy",embeddings)

# print(embedding)