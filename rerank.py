
import torch
from sentence_transformers import CrossEncoder

from data import load_products, product_text
from hybrid import hybrid_search

MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"
CANDIDATE_COUNT = 50

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"Loading cross-encoder on {DEVICE}...")

reranker = CrossEncoder(
    MODEL_NAME,
    device=DEVICE
)

products = load_products().set_index("product_id")


def rerank_search(query, k=10):
    candidates = hybrid_search(query, CANDIDATE_COUNT)

    if not candidates:
        return []

    pairs = []

    for product_id in candidates:
        row = products.loc[product_id]
        text = product_text(row)
        pairs.append((query, text))

    scores = reranker.predict(
        pairs,
        batch_size=32,
        show_progress_bar=False,
        convert_to_numpy=True
    )

    ranked = sorted(
        zip(candidates, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [int(product_id) for product_id, score in ranked[:k]]
