
import re
from rank_bm25 import BM25Okapi
from data import load_products, product_text

products = load_products()

def tokenize(text):
    return re.findall(r"\b\w+\b", str(text).lower())

product_ids = products["product_id"].tolist()

tokenized_products = [
    tokenize(product_text(row))
    for _, row in products.iterrows()
]

bm25 = BM25Okapi(tokenized_products)

def bm25_search(query, k=10):
    tokenized_query = tokenize(query)
    scores = bm25.get_scores(tokenized_query)

    top_indices = scores.argsort()[::-1][:k]

    return [int(product_ids[i]) for i in top_indices]
