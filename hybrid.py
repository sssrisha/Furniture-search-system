def rrf(rankings, k):
    scores = {}
    first_seen = {}
    for ranking_index, ranking in enumerate(rankings):
        for rank, product_id in enumerate(ranking, start=1):
            product_id = int(product_id)
            scores[product_id] = scores.get(product_id, 0.0) + 1.0 / (60 + rank)
            if product_id not in first_seen:
                first_seen[product_id] = (ranking_index, rank)

    ordered = sorted(
        scores,
        key=lambda product_id: (-scores[product_id], first_seen[product_id]),
    )
    return ordered[:k]


def hybrid_search(query, k):
    from bm25 import bm25_search
    from dense import dense_search

    dense_ranking = dense_search(query, 100)
    bm25_ranking = bm25_search(query, 100)
    return rrf([dense_ranking, bm25_ranking], k)
