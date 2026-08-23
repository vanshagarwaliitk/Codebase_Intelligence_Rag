from pathlib import Path
import json

root = Path("/Users/shyampremi/Desktop/rag_project2/compiler-main")

suffix_count = {}

# this recursively traverse the entire directory 
# this block finds suffix count for each suffix like .c , .h etc

chunks = []

for path in root.rglob("*"):
    if path.is_file():
        suffix = path.suffix
        if not suffix in suffix_count:
            suffix_count[suffix]=0
        suffix_count[suffix]+=1

        # target only those files which has suffix .c , .h

        if suffix in [".c" ,".h"]:
            text = path.read_text(encoding= "utf-8",errors="ignore")
            lines = text.splitlines()
            for i in range(0,len(lines),50):
                chunk = lines[i:i+50]
                chunk_data = {
                    "file":str(path),
                    "start_line":i+1,
                    "end_line":min(i+50,len(lines)),
                    "text":"\n".join(chunk)
                }
                chunks.append(chunk_data)
            # print(len(lines))

with open("/Users/shyampremi/Desktop/rag_project2/codebase/data/corpus1.json","w") as f:
    json.dump(chunks,f,indent=2)

print(suffix_count)
print("Total chunks",len(chunks))
print(chunks[0])