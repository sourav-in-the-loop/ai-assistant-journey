# Engineering Case Study: Embedding and Vector Index Compatibility

## Problem

A retrieval pipeline can fail even when the embedding provider and vector database are individually configured correctly. The vector index expects vectors of a fixed dimension. If the embedding model returns a different dimension, the upsert or query cannot be accepted by that index.

During the project's retrieval experiments, a dimension mismatch was encountered between a 3,072-dimensional embedding output and a Pinecone index configured for 768 dimensions. The later reviewed backend snapshot uses Mistral `mistral-embed` with 1,024 dimensions.

## Why this matters

Embedding dimensions are part of the vector index contract—not a cosmetic model setting. A change in embedding model can affect:

- Vector dimensionality.
- Embedding space and semantic neighbourhoods.
- Retrieval relevance, even when the vector shape is accepted.
- Existing stored vectors and whether they remain comparable to new query vectors.

A vector index configured for one dimension cannot safely accept vectors with another dimension. Even if two models produce vectors of the same length, their embedding spaces are not interchangeable.

## Diagnosis

The useful diagnostic is to inspect the full embedding-to-index path rather than changing random retrieval settings:

1. Identify the embedding model configured for document ingestion.
2. Identify the embedding model configured for query-time retrieval.
3. Confirm the output dimension from each path.
4. Inspect the configured vector index dimension.
5. Confirm that the same model/version and preprocessing assumptions are used for ingestion and query embeddings.

The mismatch was a configuration-contract issue between the embedding output and the vector index—not evidence that chunking, BM25, or the language model was responsible.

## Resolution principle

The durable fix is to align the embedding model and vector index dimension, then re-embed and re-index the corpus when the embedding space changes.

For the later reviewed backend snapshot:

| Component | Reviewed configuration |
|---|---|
| Embedding model | Mistral `mistral-embed` |
| Embedding dimension | 1,024 |
| Vector database | Pinecone when configured |
| Development fallback | In-memory vector store |

The earlier 3,072-versus-768 mismatch is documented as a historical debugging incident. It should not be confused with the later 1,024-dimensional configuration.

## Operational safeguards

- Keep the embedding model and expected dimension in one configuration source.
- Validate vector length before upsert and query.
- Fail clearly on mismatch; do not silently truncate or pad embeddings.
- Record model identity and dimension alongside index configuration.
- Treat an embedding-model change as a re-indexing migration.
- Use a fresh index or controlled migration when changing embedding spaces.
- Run retrieval regression tests after re-indexing.

## Verification checklist

- [ ] Ingestion and query paths use the same embedding model configuration.
- [ ] Returned vector dimension matches the index dimension.
- [ ] A known document can be ingested and retrieved.
- [ ] Representative semantic and exact-term queries still return expected evidence.
- [ ] Old vectors are not mixed with vectors from an incompatible embedding space.
- [ ] Logs expose configuration errors without leaking credentials.

## What this case taught

The vector database is only one part of the retrieval system. Embedding configuration, vector schema, ingestion, and query-time behaviour form one compatibility boundary. Making that boundary explicit prevents a class of failures that otherwise look like vague “RAG quality” problems.

## Evidence boundary

This case study records the dimension mismatch and the later configuration found in the reviewed project snapshot. It does not claim that a production migration, zero-downtime index swap, or automated schema guard was deployed. The safeguards above are engineering recommendations unless separately verified in the implementation.
