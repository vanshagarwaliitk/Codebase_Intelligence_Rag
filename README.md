# Codebase RAG Retrieval Experiments

A Retrieval-Augmented Generation (RAG) experiment for retrieving relevant source-code chunks from a C++ compiler codebase.

The project currently focuses on one core question:

> **What chunking and retrieval strategy best retrieves the source code required to answer compiler-specific questions?**

The codebase contains a lexer, parser, semantic analyzer, and LLVM code generator. The evaluation set currently contains **50 questions**:

- **43 single-hop questions** — one source-code evidence unit is required.
- **7 multi-evidence questions** — multiple source-code evidence units are required.

---

## Evaluation Metrics

### Single-hop

**Recall@K**

Whether the required evidence appears in the top K retrieved chunks.

**MRR (Mean Reciprocal Rank)**

Measures how high the first relevant chunk appears. If the first relevant chunk is at rank 1, the reciprocal rank is 1; at rank 5, it is 0.2.

**Success rate**

The proportion of single-hop questions for which the required evidence was successfully retrieved according to the evaluation criteria.

### Multi-evidence

**Average evidence coverage**

For each question, the fraction of required evidence items that were retrieved is calculated, then averaged.

**Full coverage rate**

The fraction of multi-evidence questions for which **all** required evidence items were retrieved.

---

# Experiment Results

## Experiment 1 — Fixed 100-Line Chunking

### Configuration

- Chunk size: **100 lines**
- Embedding model: **all-MiniLM-L6-v2**
- Similarity: **Cosine similarity**
- Top K: **5**

### Results

| Metric | Result |
|---|---:|
| Recall@1 | **41.86%** |
| Recall@3 | **72.09%** |
| Recall@5 | **74.42%** |
| MRR | **55.89%** |
| Single-hop success rate | **74.42%** |
| Multi-evidence avg. coverage | **75.00%** |
| Multi-evidence full coverage | **42.86%** |

### Observation

The required implementation was sometimes buried inside a larger 100-line chunk. Retrieval often returned chunks that were semantically related to the target but did not contain the required definition or implementation.

Example failure pattern:

```text
Question → BinaryExpr definition

Retrieved:
- functions that USE BinaryExpr
- semantic analysis of BinaryExpr
- parser functions that CREATE BinaryExpr

Missing:
- the actual BinaryExpr definition
```

### Hypothesis

Fixed 100-line chunks mix several semantic entities. The target definition can therefore be diluted by unrelated code in the embedding representation.

---

## Experiment 2 — Fixed 50-Line Chunking

### Configuration

- Chunk size: **50 lines**
- Embedding model: **all-MiniLM-L6-v2**
- Similarity: **Cosine similarity**
- Top K: **5**

### Results

| Metric | Result |
|---|---:|
| Recall@1 | **48.84%** |
| Recall@3 | **62.79%** |
| Recall@5 | **79.07%** |
| MRR | **59.26%** |
| Single-hop success rate | **72.09%** |
| Multi-evidence avg. coverage | **64.29%** |
| Multi-evidence full coverage | **57.14%** |

### Observation

50-line chunks produced the strongest **Recall@1, Recall@5, and MRR** among the initial fixed-size strategies.

The results indicate that smaller chunks can improve retrieval precision without making the context too small.

### Important finding

More context is **not automatically better**. The 100-line configuration had more surrounding code, but the 50-line configuration performed better on several retrieval metrics.

This suggests an optimal chunk size may exist between:

```text
Too large  → too much unrelated context
Too small  → insufficient semantic context
```

---

## Experiment 3 — Structure-Aware Chunking

### Strategy

Chunks were generated from C++ syntax structures using Tree-sitter. The initial extractor targeted structures such as:

- classes
- structs
- function definitions

### Results

| Metric | Result |
|---|---:|
| Recall@1 | **39.53%** |
| Recall@3 | **60.47%** |
| Recall@5 | **69.77%** |
| MRR | **51.32%** |
| Single-hop success rate | **69.77%** |
| Multi-evidence avg. coverage | **60.71%** |
| Multi-evidence full coverage | **28.57%** |

### Observation

The initial structure-aware strategy performed worse than the fixed 50-line baseline.

This does **not** prove that structure-aware chunking is inherently worse. It shows that the current structural extraction strategy is not yet competitive.

---

## Experiment 4 — Structure-Aware + Local Context

Each structural chunk was expanded with nearby structural chunks while attempting to maintain a roughly 50-line budget.

### Results

| Metric | Result |
|---|---:|
| Recall@1 | **39.53%** |
| Recall@3 | **60.47%** |
| Recall@5 | **67.44%** |
| MRR | **50.85%** |
| Single-hop success rate | **67.44%** |
| Multi-evidence avg. coverage | **55.95%** |
| Multi-evidence full coverage | **14.29%** |

### Observation

Adding nearby structural context did not improve the initial Tree-sitter strategy. In the current implementation it performed worse than both fixed-size baselines.

---

# Strategy Comparison

| Strategy | R@1 | R@3 | R@5 | MRR | Success | Multi Avg. Coverage | Full Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed 100 lines | 41.86% | **72.09%** | 74.42% | 55.89% | **74.42%** | **75.00%** | 42.86% |
| Fixed 50 lines | **48.84%** | 62.79% | **79.07%** | **59.26%** | 72.09% | 64.29% | **57.14%** |
| Structure-aware | 39.53% | 60.47% | 69.77% | 51.32% | 69.77% | 60.71% | 28.57% |
| Structure-aware + context | 39.53% | 60.47% | 67.44% | 50.85% | 67.44% | 55.95% | 14.29% |

### Current baseline

The **50-line fixed-size strategy** is currently the strongest overall retrieval baseline, particularly on Recall@5 and MRR.

---

# Current Problems Discovered

The experiments have exposed several different failure modes. They should not all be treated as chunking problems.

## 1. Missing source files in the corpus

The structure-aware corpus was found to completely omit:

```text
semantic_analyzer/datatype.h
```

This happened because the Tree-sitter extractor only included:

```python
STRUCTURE_TYPES = {
    "class_specifier": "class",
    "struct_specifier": "struct",
    "function_definition": "function",
}
```

An enum such as `DataType` is represented by Tree-sitter as an `enum_specifier`, so it was not extracted.

Therefore a question whose required evidence is `datatype.h` cannot succeed regardless of retrieval quality.

**Classification:** ingestion / corpus coverage failure.

---

## 2. Natural-language query vs. source-code symbol mismatch

This is a major retrieval issue discovered through manual testing.

For example:

```text
How is an identifier represented in the AST?
```

did not retrieve the `IdentifierExpr` definition reliably.

But:

```text
How is IdentifierExpr represented in the AST?
```

immediately retrieved the correct `IdentifierExpr` chunk at rank 1.

Similarly:

```text
How is a numeric literal represented in the AST?
```

failed to retrieve `NumberExpr` in the top 5, while:

```text
How is NumberExpr represented in the AST?
```

retrieved the correct definition at rank 1.

This suggests the embedding retriever is often matching the **general semantic concept** rather than the **specific implementation symbol**.

**Classification:** query representation / retrieval ranking problem.

---

## 3. Semantically related but incorrect chunks often rank highly

Typical example:

```text
Question:
How does the compiler implement logical AND for a BinaryExpr?
```

The correct target is:

```text
CodeGenerator::generateAndBinaryExpression
```

but embedding retrieval can instead return:

```text
Parser::logical_and
Parser::logical_or
Parser::bitwise_and
Parser::bitwise_or
```

These chunks are semantically related and therefore receive high embedding similarity, but they do not contain the required evidence.

**Classification:** ranking / retrieval precision problem.

---

## 4. Initial structural extraction of C++ methods is imperfect

C++ qualified functions such as:

```cpp
Expr* Parser::assignment() { ... }
```

can be represented by nested Tree-sitter declarator nodes. The extractor previously produced cases such as:

```text
SemanticAnalyzer::currentscope → anonymous_function
CodeGenerator::currentscope → anonymous_function
CodeGenerator::lookup → anonymous_function
```

This shows that structural extraction of C++ declarations needs additional handling for qualified names and declarator structure.

**Classification:** structural extraction problem.

---

## 5. Very small structural chunks lose useful context

A pure function/class chunk can be structurally precise but contain very little contextual vocabulary.

For example:

```text
class IdentifierExpr
```

is highly precise, but a larger surrounding chunk may contain related concepts such as `Expr`, `Identifier`, parser logic, and AST construction.

This may explain part of the gap between structural chunks and the 50-line baseline.

**Classification:** chunk representation / context problem.

---

## 6. Multi-evidence retrieval is substantially harder

Multi-evidence questions require assembling evidence from multiple stages of the compiler:

```text
Parser
   ↓
Semantic Analyzer
   ↓
Code Generator
```

For example:

```text
Parser::assignment
        ↓
SemanticAnalyzer::analyzeAssignExpression
        ↓
CodeGenerator::generateAssignExpression
```

A single embedding query must retrieve several distinct but related implementation units.

**Classification:** multi-hop / retrieval coverage problem.

---

# Important Conclusions So Far

1. **50-line fixed chunks are currently the strongest baseline.**
2. **100-line chunks are not automatically better simply because they contain more context.**
3. **The current Tree-sitter implementation is not yet a fair test of structure-aware retrieval**, because the extractor has corpus-coverage and C++ declaration-extraction issues.
4. **Some failures are clearly retrieval/query failures rather than chunking failures.**
5. **Missing evidence from the corpus must be fixed before comparing retrieval strategies.**
6. Exact code symbols such as `IdentifierExpr`, `NumberExpr`, `analyzeAssignExpression`, and `generateAndBinaryExpression` are highly informative retrieval signals.

---

# Current Direction

The immediate goal is to separate the system into clear stages:

```text
Source Code
    ↓
Ingestion
    ↓
Chunking
    ↓
Embeddings
    ↓
Candidate Retrieval
    ↓
Ranking / Reranking
    ↓
Evaluation
```

Future experiments will therefore distinguish between:

- corpus coverage
- structural extraction quality
- chunk representation
- semantic retrieval
- lexical/symbol matching
- reranking
- multi-evidence retrieval

A more robust C++ AST approach, such as Clang AST-based extraction, is being considered for the next stage instead of continuing to expand the current Tree-sitter extractor immediately.

---

# Project Status

**Current best baseline:** 50-line fixed chunking.

**Current major limitation:** embedding-only retrieval frequently retrieves semantically related code instead of the exact implementation requested by the question.

**Current ingestion issue:** the initial structure-aware corpus omitted `datatype.h` because enum declarations were not extracted.

**Next priority:** establish reliable corpus coverage and analyze retrieval failures question-by-question before introducing more complex retrieval infrastructure.
