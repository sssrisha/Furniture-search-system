def rrf(rankings, k, bm25_weight=1.0, dense_weight=1.0, rrf_constant=60):
    scores = {}
    first_seen = {}
    weighted_rankings = (
        (rankings[0], dense_weight),
        (rankings[1], bm25_weight),
    )
    for ranking_index, (ranking, weight) in enumerate(weighted_rankings):
        for rank, product_id in enumerate(ranking, start=1):
            product_id = int(product_id)
            scores[product_id] = scores.get(product_id, 0.0) + weight / (rrf_constant + rank)
            if product_id not in first_seen:
                first_seen[product_id] = (ranking_index, rank)

    ordered = sorted(
        scores,
        key=lambda product_id: (-scores[product_id], first_seen[product_id]),
    )
    return ordered[:k]


def hybrid_search(
    query,
    k,
    bm25_weight=1.0,
    dense_weight=1.0,
    rrf_constant=60,
):
    from bm25 import bm25_search
    from dense import dense_search

    dense_ranking = dense_search(query, 100)
    bm25_ranking = bm25_search(query, 100)
    return rrf(
        [dense_ranking, bm25_ranking],
        k,
        bm25_weight=bm25_weight,
        dense_weight=dense_weight,
        rrf_constant=rrf_constant,
    )
