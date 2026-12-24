"""Evaluate hybrid_search vs rerank_search on the DEFAULT DEV SPLIT ONLY."""

import os

# Disable Xet backend before Hugging Face model downloads.
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")

from data import load_queries, split_queries
from evaluate import evaluate
from hybrid import hybrid_search
from rerank import MODEL_NAME, _get_product_texts, _get_reranker, rerank_search


def main() -> None:
    queries = load_queries()
    dev_split, _ = split_queries(queries)
    print(f"Running DEV split evaluation only ({len(dev_split)} queries).")
    print(f"Cross-encoder model: {MODEL_NAME}")

    # Preload model and catalog text map before timing rerank_search.
    _get_product_texts()
    _get_reranker()

    # Warm up hybrid search once to avoid one-time import/connection overhead skew.
    sample_query = str(dev_split.iloc[0]["query"])
    hybrid_search(sample_query, k=50)
    rerank_search(sample_query, k=50)

    print("\nEvaluating hybrid_search (dev split)...")
    hybrid_summary, hybrid_results = evaluate(hybrid_search, dev_split)
    hybrid_results.to_csv("hybrid_dev_results.csv", index=False)

    print("Evaluating rerank_search (dev split)...")
    rerank_summary, rerank_results = evaluate(rerank_search, dev_split)
    rerank_results.to_csv("rerank_dev_results.csv", index=False)

    ndcg_delta = rerank_summary["NDCG@10"] - hybrid_summary["NDCG@10"]
    recall_delta = rerank_summary["Recall@50"] - hybrid_summary["Recall@50"]
    latency_delta = rerank_summary["p95_latency_ms"] - hybrid_summary["p95_latency_ms"]

    print("\n=== DEV SPLIT RESULTS (DO NOT USE TEST SPLIT) ===")
    print(
        f"Hybrid   -> NDCG@10: {hybrid_summary['NDCG@10']:.6f} | "
        f"Recall@50: {hybrid_summary['Recall@50']:.6f} | "
        f"p95 latency: {hybrid_summary['p95_latency_ms']:.2f} ms"
    )
    print(
        f"Rerank   -> NDCG@10: {rerank_summary['NDCG@10']:.6f} | "
        f"Recall@50: {rerank_summary['Recall@50']:.6f} | "
        f"p95 latency: {rerank_summary['p95_latency_ms']:.2f} ms"
    )
    print(
        f"Delta    -> NDCG@10: {ndcg_delta:+.6f} | "
        f"Recall@50: {recall_delta:+.6f} | "
        f"Additional p95 latency: {latency_delta:+.2f} ms"
    )


if __name__ == "__main__":
    main()
