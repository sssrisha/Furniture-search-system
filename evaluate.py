
import time
import numpy as np
import pandas as pd

from data import load_labels, load_queries

labels = load_labels()
queries = load_queries()

def evaluate(search_fn, split):

    results = []

    for _, query_row in split.iterrows():

        query_id = query_row["query_id"]
        query_text = query_row["query"]

        start = time.perf_counter()
        retrieved_ids = search_fn(query_text, k=50)
        latency = (time.perf_counter() - start) * 1000

        query_labels = labels[labels["query_id"] == query_id]

        relevance = dict(zip(
            query_labels["product_id"],
            query_labels["label"].map({
                "Exact": 2,
                "Partial": 1,
                "Irrelevant": 0
            })
        ))

        # NDCG@10
        dcg = sum(
            (2 ** relevance.get(pid, 0) - 1) / np.log2(rank + 2)
            for rank, pid in enumerate(retrieved_ids[:10])
        )

        ideal_grades = sorted(relevance.values(), reverse=True)[:10]

        idcg = sum(
            (2 ** grade - 1) / np.log2(rank + 2)
            for rank, grade in enumerate(ideal_grades)
        )

        ndcg = dcg / idcg if idcg > 0 else 0

        # Recall@50
        relevant_products = query_labels[
            query_labels["label"].isin(["Exact", "Partial"])
        ]["product_id"].tolist()

        recall = (
            len(set(retrieved_ids[:50]) & set(relevant_products))
            / min(50, len(relevant_products))
            if relevant_products else 0
        )

        results.append({
            "query_id": query_id,
            "query": query_text,
            "ndcg@10": ndcg,
            "recall@50": recall,
            "latency_ms": latency
        })

    results_df = pd.DataFrame(results)

    summary = {
        "NDCG@10": results_df["ndcg@10"].mean(),
        "Recall@50": results_df["recall@50"].mean(),
        "p95_latency_ms": np.percentile(results_df["latency_ms"], 95)
    }

    return summary, results_df
