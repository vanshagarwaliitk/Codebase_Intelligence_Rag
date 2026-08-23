from pathlib import Path
from tree_sitter import Language,Parser
import tree_sitter_cpp

CPP_LANGUAGE = Language(tree_sitter_cpp.language())

parser = Parser(CPP_LANGUAGE)

STRUCTURE_TYPES = {
    "class_specifier": "class",
    "struct_specifier": "struct",
    "function_definition": "function",
}

def read_file(path):

    return Path(path).read_bytes()

def find_function_declarator(node):
    """
    Recursively find the function_declarator node
    inside a function_definition's declarator subtree.
    """
    if node.type == "function_declarator":
        return node

    for child in node.children:
        result = find_function_declarator(child)
        if result is not None:
            return result

    return None


def get_node_name(node, source):

    if node.type == "function_definition":

        # Start from the outer declarator.
        declarator = node.child_by_field_name("declarator")

        if declarator is None:
            return "anonymous_function"

        # Find the actual function_declarator regardless of
        # pointer/reference/parenthesized wrapper nodes.
        function_declarator = find_function_declarator(declarator)

        if function_declarator is None:
            return "anonymous_function"

        # The name lives in the declarator field of
        # function_declarator.
        name_node = function_declarator.child_by_field_name(
            "declarator"
        )

        if name_node is None:
            return "anonymous_function"

        return source[
            name_node.start_byte:name_node.end_byte
        ].decode("utf-8", errors="ignore")

    # class / struct
    for child in node.children:

        if child.type in {
            "type_identifier",
            "identifier"
        }:
            return source[
                child.start_byte:child.end_byte
            ].decode("utf-8", errors="ignore")

    return "anonymous"
# -----------------------------
# Traverse syntax tree
# -----------------------------

def extract_structures(node, source, file_path, chunks):

    if node.type in STRUCTURE_TYPES:

        structure_type = STRUCTURE_TYPES[node.type]

        name = get_node_name(node, source)

        start_line = node.start_point[0] + 1
        end_line = node.end_point[0] + 1

        text = source[
            node.start_byte:node.end_byte
        ].decode("utf-8")

        chunks.append({
            "file": str(file_path),
            "type": structure_type,
            "name": name,
            "start_line": start_line,
            "end_line": end_line,
            "text": text
        })

        # Important:
        # Don't recursively add the methods
        # inside a class right now.
        #
        # Otherwise you get both:
        #   class Parser
        #   Parser::foo()
        #
        # and we want to experiment with
        # function-level chunks separately.

        if node.type == "class_specifier" or node.type == "struct_specifier":
            return

    for child in node.children:

        extract_structures(
            child,
            source,
            file_path,
            chunks
        )


# -----------------------------
# Chunk one file
# -----------------------------

def chunk_file(file_path):

    source = read_file(file_path)

    tree = parser.parse(source)

    chunks = []

    extract_structures(
        tree.root_node,
        source,
        file_path,
        chunks
    )

    return chunks


# -----------------------------
# Chunk entire directory
# -----------------------------

def chunk_directory(root_directory):

    root = Path(root_directory)

    all_chunks = []

    for path in root.rglob("*"):

        if path.suffix not in {".h", ".cpp", ".cc", ".cxx"}:
            continue

        try:

            chunks = chunk_file(path)

            all_chunks.extend(chunks)

        except Exception as e:

            print(
                f"Failed: {path}"
                f" -> {e}"
            )

    return all_chunks

def add_context(chunks, max_lines=50):
    """
    Expand each structural function chunk with nearby functions
    from the same file, while keeping the total line span <= max_lines.
    """

    # Group chunks by file
    files = {}

    for chunk in chunks:
        files.setdefault(chunk["file"], []).append(chunk)

    expanded_chunks = []

    for file_path, file_chunks in files.items():

        # Sort by source position
        file_chunks.sort(key=lambda x: x["start_line"])

        for i, target in enumerate(file_chunks):

            # Start with the target itself
            selected = [target]

            start_line = target["start_line"]
            end_line = target["end_line"]

            left = i - 1
            right = i + 1

            # Expand outward while staying within budget
            while True:

                candidates = []

                if left >= 0:
                    candidates.append(
                        ("left", file_chunks[left])
                    )

                if right < len(file_chunks):
                    candidates.append(
                        ("right", file_chunks[right])
                    )

                if not candidates:
                    break

                added = False

                # Prefer the closer chunk
                candidates.sort(
                    key=lambda x: abs(
                        x[1]["start_line"] - target["start_line"]
                    )
                )

                for side, candidate in candidates:

                    new_start = min(
                        start_line,
                        candidate["start_line"]
                    )

                    new_end = max(
                        end_line,
                        candidate["end_line"]
                    )

                    if new_end - new_start + 1 <= max_lines:

                        selected.append(candidate)

                        start_line = new_start
                        end_line = new_end

                        if side == "left":
                            left -= 1
                        else:
                            right += 1

                        added = True
                        break

                if not added:
                    break

            # Remove duplicates and sort by source position
            selected = sorted(
                {
                    id(c): c
                    for c in selected
                }.values(),
                key=lambda x: x["start_line"]
            )

            # Combine their text
            combined_text = "\n\n".join(
                c["text"]
                for c in selected
            )

            expanded_chunks.append({
                "file": target["file"],
                "type": "structure_with_context",
                "name": target["name"],
                "target_start_line": target["start_line"],
                "target_end_line": target["end_line"],
                "start_line": start_line,
                "end_line": end_line,
                "text": combined_text
            })

    return expanded_chunks