import json
import numpy as np
from retrievel import Retriever

CORPUS_PATH = "/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus2.json"
EMBEDDINGS_PATH = "/Users/shyampremi/Desktop/rag_project2/codebase/embeddings/embeddings2.npy"

with open(CORPUS_PATH, "r") as f:
    chunks = json.load(f)

embeddings = np.load(EMBEDDINGS_PATH)

retriever = Retriever(chunks, embeddings)

question = input("Enter your query: ")

results = retriever.search(question)

print("\n" + "=" * 80)
print("QUERY:", question)
print("=" * 80)

for rank, result in enumerate(results, 1):
    chunk = result["chunk"]

    print(f"\nRank {rank}")
    print("Score:", result["score"])
    print("File:", chunk["file"])
    print("Lines:", chunk["start_line"], "-", chunk["end_line"])
    print("-" * 80)
    print(chunk["text"])