import json
import numpy as np

from retrievel import Retriever


# -----------------------------
# Load corpus
# -----------------------------

with open(
    "/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus3.json",
    "r"
) as f:
    chunks = json.load(f)


# -----------------------------
# Load embeddings
# -----------------------------

embeddings = np.load(
    "/Users/shyampremi/Desktop/rag_project2/codebase/embeddings/embeddings3.npy"
)


# -----------------------------
# Create retriever
# -----------------------------

retriever = Retriever(chunks, embeddings)


# -----------------------------
# Load evaluation questions
# -----------------------------

with open(
    "//Users/shyampremi/Desktop/rag_project2/codebase/queries/queries.json",
    "r"
) as f:
    queries = json.load(f)


all_results = []


# -----------------------------
# Run every query
# -----------------------------

for query_data in queries:

    question = query_data["question"]

    print("\n" + "=" * 80)
    print("Question:", question)
    print("=" * 80)

    results = retriever.search(question)

    query_result = {
        "id": query_data["id"],
        "question": question,
        "type": query_data["type"],
        "required_evidence": query_data["required_evidence"],
        "results": [],
        
        # -----------------------------
        # Fill these manually later
        # -----------------------------
        "evaluation": {
            "success": None,
            "best_rank": None,
            "evidence_found": None,
            "evidence_required": None,
            "coverage": None,
            "notes": ""
        }
    }

    for rank, result in enumerate(results, start=1):

        chunk = result["chunk"]

        print("\nRank:", rank)
        print("Score:", result["score"])
        print("File:", chunk["file"])
        print(
            "Lines:",
            chunk["start_line"],
            "-",
            chunk["end_line"]
        )

        print(chunk["text"])

        query_result["results"].append({
            "rank": rank,
            "score": result["score"],
            "file": chunk["file"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "text": chunk["text"]
        })

    all_results.append(query_result)


# -----------------------------
# Save all retrieval results
# -----------------------------

with open(
    "/Users/shyampremi/Desktop/rag_project2/Experiments(100sizechunking)/results3.json",
    "w"
) as f:
    json.dump(all_results, f, indent=4)


print("\nAll queries completed.")
print("Results saved.")