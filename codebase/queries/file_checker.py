import json

CORPUS = "/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus2.json"
QUERIES = "/Users/shyampremi/Desktop/rag_project2/codebase/queries/queries.json"

with open(CORPUS) as f:
    chunks = json.load(f)

with open(QUERIES) as f:
    queries = json.load(f)

corpus_files = {
    chunk["file"]
    for chunk in chunks
}

missing = set()

for q in queries:
    for evidence in q["required_evidence"]:
        required_file = evidence["file"]

        # Compare basename because corpus paths are absolute
        found = any(
            path.endswith("/" + required_file)
            for path in corpus_files
        )

        if not found:
            missing.add(required_file)

print("Missing required files:")
for f in sorted(missing):
    print(f)