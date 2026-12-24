# Search Evaluation Results

## Test protocol

Evaluated the fixed test split produced by `split_queries(load_queries())` with `random_state=42` (180 queries). The search implementations and settings were not tuned on this split. Metrics below are direct outputs from `evaluate.py`; latency is measured per query and summarized at p95.

## Availability and run checks

| Method/component | Check |
|---|---|
| `bm25_search` | Ran successfully; returned 10 results in a smoke query. |
| `dense_search` | Ran successfully; returned 10 results. Qdrant contained 42,994 points. |
| `hybrid_search` | Ran successfully; returned 10 results. |
| `rerank_search` | **Unavailable:** no `rerank_search` definition or reranker module exists in the project Python files, so it could not be run or evaluated. Recall@50 and whether it returns fewer than 50 results are therefore unavailable. No teammate code was rewritten. |
| `app.py` | Streamlit started successfully; `http://localhost:8501/_stcore/health` returned `ok`. The app identifies its result panels as sample placeholders, not live search integration. |

## Test-split metrics

Differences are each method's metric minus BM25's metric. For p95 latency, a negative difference means faster than BM25.

| Method | NDCG@10 | Difference vs BM25 | Recall@50 | Difference vs BM25 | p95 latency (ms) | Difference vs BM25 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| BM25 | 0.635327 | 0.000000 | 0.690505 | 0.000000 | 78.30 | 0.00 |
| Dense | 0.616131 | -0.019196 | 0.665281 | -0.025224 | 37.42 | -40.88 |
| Hybrid | 0.684268 | +0.048941 | 0.722992 | +0.032487 | 108.55 | +30.25 |
| Rerank | Not run | Not available | Not run | Not available | Not run | Not available |

## Per-query hybrid NDCG@10 comparisons

Hybrid beats BM25:

| Query | BM25 NDCG@10 | Hybrid NDCG@10 | Difference |
|---|---:|---:|---:|
| bathroom vanity knobs | 0.000000 | 0.624330 | +0.624330 |
| oriental vanity | 0.000000 | 0.526330 | +0.526330 |
| dining room tables | 0.318340 | 0.823700 | +0.505360 |

Hybrid is worse than BM25:

| Query | BM25 NDCG@10 | Hybrid NDCG@10 | Difference |
|---|---:|---:|---:|
| certified international melamine | 1.000000 | 0.309352 | -0.690648 |
