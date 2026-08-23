import json

RESULTS = "/Users/shyampremi/Desktop/rag_project2/Experiments(100sizechunking)/results3.json"

with open(RESULTS,"r") as f:
    results = json.load(f)

single_hop =[
    x for x in results 
    if x["type"]=="single_hop"
]

multi_evidence = [
    x for x in results
    if x["type"] == "multi_evidence"
]

# -----------------------------
# Single-hop metrics
# -----------------------------

def recall_at_k(data, k):

    if not data:
        return 0

    hits = 0

    for item in data:

        evaluation = item["evaluation"]

        if (
            evaluation["best_rank"] is not None
            and evaluation["best_rank"] <= k
        ):
            hits += 1

    return hits / len(data)

def mrr(data):

    if not data:
        return 0

    total = 0

    for item in data:

        rank = item["evaluation"]["best_rank"]

        if rank is not None:
            total += 1 / rank

    return total / len(data)

success_rate = sum(
    1 for x in single_hop
    if x["evaluation"]["success"]
) / len(single_hop)

print("Single-hop questions:", len(single_hop))
print("Recall@1:", recall_at_k(single_hop, 1))
print("Recall@3:", recall_at_k(single_hop, 3))
print("Recall@5:", recall_at_k(single_hop, 5))
print("MRR:", mrr(single_hop))
print("Success rate:", success_rate)


# -----------------------------
# Multi-evidence metrics
# -----------------------------

if multi_evidence:

    avg_coverage = sum(
        x["evaluation"]["coverage"]
        for x in multi_evidence
    ) / len(multi_evidence)

    full_coverage = sum(
        1
        for x in multi_evidence
        if x["evaluation"]["coverage"] == 1.0
    ) / len(multi_evidence)

    print("\nMulti-evidence questions:", len(multi_evidence))
    print("Average evidence coverage:", avg_coverage)
    print("Full coverage rate:", full_coverage)