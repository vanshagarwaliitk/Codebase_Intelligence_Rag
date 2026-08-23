from structure_aware_chunks import chunk_directory
from structure_aware_chunks import add_context
import json

ROOT = "/Users/shyampremi/Desktop/rag_project2/compiler-main"

chunks = chunk_directory(ROOT)

chunks = chunk_directory(ROOT)

context_chunks = add_context(
    chunks,
    max_lines=50
)

with open(
    "/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus4.json",
    "w"
) as f:
    json.dump(chunks, f, indent=4)

print("Total chunks:", len(chunks))

for chunk in chunks[:len(chunks)]:

    print(
        chunk["type"],
        chunk["name"],
        chunk["file"],
        f"{chunk['start_line']}-{chunk['end_line']}"
    )