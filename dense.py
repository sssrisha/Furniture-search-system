import pandas as pd
from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from data import load_products, product_text


COLLECTION_NAME = "products"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
DIMENSIONS = 384
BATCH_SIZE = 128

embedding_model = TextEmbedding(model_name=MODEL_NAME)
client = QdrantClient(url="http://localhost:6333")


def _ensure_collection():
    if client.collection_exists(COLLECTION_NAME):
        info = client.get_collection(COLLECTION_NAME)
        vectors = info.config.params.vectors
        if getattr(vectors, "size", None) != DIMENSIONS:
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' has vector size "
                f"{getattr(vectors, 'size', None)} instead of {DIMENSIONS}"
            )
        if getattr(vectors, "distance", None) != Distance.COSINE:
            raise RuntimeError(
                f"Collection '{COLLECTION_NAME}' does not use cosine distance"
            )
        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=DIMENSIONS, distance=Distance.COSINE),
    )


def build_index(limit=None):
    products = load_products()
    if limit is not None:
        products = products.iloc[:limit]

    _ensure_collection()
    target_count = len(products)
    current_count = client.count(COLLECTION_NAME, exact=True).count
    if limit is None and current_count == target_count:
        return current_count
    if limit is not None and current_count >= target_count:
        return current_count

    texts = [product_text(row) for _, row in products.iterrows()]
    vectors = embedding_model.passage_embed(texts)

    points = []
    for (_, row), vector in zip(products.iterrows(), vectors):
        product_class = row["product_class"]
        if pd.isna(product_class):
            product_class = None
        else:
            product_class = str(product_class)
        average_rating = row["average_rating"]
        if pd.isna(average_rating):
            average_rating = None

        payload = {
            "product_name": "" if pd.isna(row["product_name"]) else str(row["product_name"]),
            "product_class": product_class,
            "average_rating": average_rating,
        }
        points.append(
            PointStruct(
                id=int(row["product_id"]),
                vector=vector.tolist(),
                payload=payload,
            )
        )

    for start in range(0, len(points), BATCH_SIZE):
        client.upsert(
            collection_name=COLLECTION_NAME,
            wait=True,
            points=points[start:start + BATCH_SIZE],
        )

    return client.count(COLLECTION_NAME, exact=True).count


def dense_search(query, k):
    query_vector = next(embedding_model.query_embed([query])).tolist()
    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=k,
        with_payload=False,
    )
    return [int(hit.id) for hit in response.points]


if __name__ == "__main__":
    print(build_index(limit=None))
