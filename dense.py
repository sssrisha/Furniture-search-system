
import os
import pandas as pd
import onnxruntime as ort
from fastembed import TextEmbedding
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from data import load_products, product_text

COLLECTION_NAME = "products"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
DIMENSIONS = 384
BATCH_SIZE = 512

# Explicitly use the NVIDIA GPU
available_providers = ort.get_available_providers()
providers = (
    ["CUDAExecutionProvider", "CPUExecutionProvider"]
    if "CUDAExecutionProvider" in available_providers
    else ["CPUExecutionProvider"]
)

embedding_model = TextEmbedding(
    model_name=MODEL_NAME,
    providers=providers
)

# Use local Qdrant storage in Google Colab
local_path = os.getenv("QDRANT_LOCAL_PATH")

if local_path:
    client = QdrantClient(path=local_path)
else:
    client = QdrantClient(
        url=os.getenv("QDRANT_URL", "http://localhost:6333")
    )


def _ensure_collection():
    if client.collection_exists(COLLECTION_NAME):
        info = client.get_collection(COLLECTION_NAME)
        vectors = info.config.params.vectors

        if getattr(vectors, "size", None) != DIMENSIONS:
            raise RuntimeError("Incorrect vector dimensions.")

        if getattr(vectors, "distance", None) != Distance.COSINE:
            raise RuntimeError("Incorrect distance metric.")

        return

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=DIMENSIONS,
            distance=Distance.COSINE
        )
    )


def build_index(limit=None, batch_size=BATCH_SIZE):
    products = load_products()

    if limit is not None:
        products = products.iloc[:limit].copy()

    _ensure_collection()

    target_ids = set(products["product_id"].astype(int))

    # Identify already indexed products.
    existing_ids = set()
    offset = None

    while True:
        records, offset = client.scroll(
            collection_name=COLLECTION_NAME,
            limit=1000,
            offset=offset,
            with_payload=False,
            with_vectors=False
        )

        existing_ids.update(int(record.id) for record in records)

        if offset is None:
            break

    existing_ids &= target_ids

    products = products[
        ~products["product_id"].astype(int).isin(existing_ids)
    ].reset_index(drop=True)

    total = len(target_ids)
    processed = len(existing_ids)

    print(f"Already indexed: {processed}/{total}", flush=True)

    # Generate and upload embeddings in batches.
    for start in range(0, len(products), batch_size):
        batch = products.iloc[start:start + batch_size]

        texts = [
            product_text(row)
            for _, row in batch.iterrows()
        ]

        vectors = list(embedding_model.passage_embed(texts))

        points = []

        for (_, row), vector in zip(batch.iterrows(), vectors):
            product_class = row["product_class"]
            product_class = (
                None if pd.isna(product_class)
                else str(product_class)
            )

            average_rating = row["average_rating"]
            average_rating = (
                None if pd.isna(average_rating)
                else average_rating
            )

            points.append(
                PointStruct(
                    id=int(row["product_id"]),
                    vector=vector.tolist(),
                    payload={
                        "product_name": (
                            "" if pd.isna(row["product_name"])
                            else str(row["product_name"])
                        ),
                        "product_class": product_class,
                        "average_rating": average_rating
                    }
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points,
            wait=True
        )

        processed += len(points)

        print(
            f"Progress: {processed}/{total} "
            f"({processed / total * 100:.1f}%)",
            flush=True
        )

    return client.count(COLLECTION_NAME, exact=True).count


def dense_search(query, k):
    query_vector = next(
        embedding_model.query_embed([query])
    ).tolist()

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=k,
        with_payload=False
    )

    return [int(hit.id) for hit in response.points]


if __name__ == "__main__":
    print(build_index(limit=None))
