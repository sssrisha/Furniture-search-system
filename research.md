# WANDS and Vector Search Research

## WANDS dataset

### Source and local verification

- Primary dataset source: [Wayfair/WANDS README](https://github.com/wayfair/WANDS)
- README's dataset README: [WANDS README.md](https://raw.githubusercontent.com/wayfair/WANDS/main/README.md)
- Raw files:
  - [product.csv](https://raw.githubusercontent.com/wayfair/WANDS/main/dataset/product.csv)
  - [query.csv](https://raw.githubusercontent.com/wayfair/WANDS/main/dataset/query.csv)
  - [label.csv](https://raw.githubusercontent.com/wayfair/WANDS/main/dataset/label.csv)

The repository README states that WANDS contains 42,994 candidate products, 480 queries, and 233,448 relevance judgments. The repository README also says the tabular data is under `dataset/` in `product.csv`, `query.csv`, and `label.csv`.

### Files and columns

**`product.csv`**:

| Column | README description | Local parsed type |
|---|---|---|
| `product_id` | Product ID | integer |
| `product_name` | Product name | string |
| `product_class` | Product category | string |
| `category_hierarchy` | Parent categories, `/` delimited | string |
| `product_description` | Product description | string |
| `product_features` | Pipe-delimited `attribute:value` pairs | string |
| `rating_count` | Number of ratings | float |
| `average_rating` | Average rating | float |
| `review_count` | Number of reviews | float |

**`query.csv`**: `query_id` (unique ID), `query` (query text), `query_class` (category).

**`label.csv`**: `id` (annotation ID), `query_id`, `product_id`, `label` (`Exact`, `Partial`, or `Irrelevant`).

Column descriptions come from the WANDS README. Data types above were verified locally after reading the raw CSV with `pandas.read_csv(..., sep="\t")`; they are observations from the downloaded file rather than explicitly declared by the README.

### Missing values

The local raw `product.csv` download was parsed with `sep="\t"` and contained 42,994 rows and 9 columns. Verified missing-value counts:

| Column | Missing rows |
|---|---:|
| `product_id` | 0 |
| `product_name` | 0 |
| `product_class` | 2,852 |
| `category_hierarchy` | 1,556 |
| `product_description` | 6,008 |
| `product_features` | 0 |
| `rating_count` | 9,452 |
| `average_rating` | 9,452 |
| `review_count` | 9,452 |

Missing values in `query.csv` and `label.csv` were not fully counted in this research step. **UNVERIFIED**: exact missing-value counts for those two files.

For this project, `product_name` and `product_description` should be treated defensively: missing text becomes `""`, and `product_text(row)` returns `name + " " + description` as a single string.

## FastEmbed

Sources:

- [FastEmbed documentation](https://qdrant.github.io/fastembed/)
- [Supported text embedding models](https://qdrant.github.io/fastembed/examples/Supported_Models/)
- [FastEmbed retrieval usage with Qdrant](https://qdrant.github.io/fastembed/qdrant/Usage_With_Qdrant/)
- [FastEmbed source: supported BGE model metadata](https://raw.githubusercontent.com/qdrant/fastembed/main/fastembed/text/onnx_embedding.py)

The supported-model metadata identifies `BAAI/bge-small-en-v1.5` as a 384-dimensional English text embedding model with 512-token input truncation and quantized ONNX weights.

Install:

```powershell
python -m pip install fastembed
```

For use through Qdrant's convenience APIs, the docs also provide:

```powershell
python -m pip install "qdrant-client[fastembed]"
```

Exact direct-library API used in this project:

```python
from fastembed import TextEmbedding

model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
passage_vectors = list(model.passage_embed(texts))
query_vector = list(model.query_embed(query))[0]
```

The direct API and method names above are supported by the FastEmbed usage documentation and source package structure. **UNVERIFIED at runtime**: the installed package version and its exact accepted constructor keyword names have not yet been resolved in this environment. The package will download model files on first initialization unless a cache is already available.

FastEmbed cache considerations:

- Default cache: temporary directory cache, or `FASTEMBED_CACHE_PATH` if set.
- Persistent cache can be supplied with `cache_dir=...`.
- Containers should mount the cache as a writable volume.
- First model load requires network access and may be slow or fail behind a restricted proxy.

## Qdrant

Sources:

- [Qdrant local quickstart](https://qdrant.tech/documentation/quickstart/)
- [Qdrant Python client README](https://raw.githubusercontent.com/qdrant/qdrant-client/master/README.md)
- [Qdrant Python client source](https://raw.githubusercontent.com/qdrant/qdrant-client/master/qdrant_client/qdrant_client.py)
- [Qdrant similarity search documentation](https://qdrant.tech/documentation/search/search/)

Setup with Docker:

```powershell
docker pull qdrant/qdrant
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

REST is available on `http://localhost:6333`; gRPC is exposed on `6334`. Docker must be running before Python searches execute.

Python client setup:

```powershell
python -m pip install qdrant-client
```

Create the client:

```python
from qdrant_client import QdrantClient

client = QdrantClient(url="http://localhost:6333")
```

Create the `products` collection:

```python
from qdrant_client.models import Distance, VectorParams

client.create_collection(
    collection_name="products",
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
)
```

Upsert integer-ID points:

```python
from qdrant_client.models import PointStruct

client.upsert(
    collection_name="products",
    wait=True,
    points=[
        PointStruct(
            id=int(product_id),
            vector=vector,
            payload={
                "product_name": product_name,
                "product_class": product_class,
                "average_rating": average_rating,
            },
        )
        for product_id, vector, product_name, product_class, average_rating in batch
    ],
)
```

Dense search:

```python
response = client.query_points(
    collection_name="products",
    query=query_vector,
    limit=k,
    with_payload=False,
)
hits = response.points
```

The point ID is returned by `hit.id`. This project must convert each ID to `int` and return only product IDs. Qdrant IDs can be unsigned integers or UUIDs; WANDS integer IDs fit the unsigned-integer form.

The exact method/parameter names above are based on the current Qdrant Quickstart and Python README/source. **UNVERIFIED at runtime**: compatibility of the installed `qdrant-client` package with the installed FastEmbed package and running Qdrant image must be checked before coding.

## Risks and setup requirements

1. Docker Desktop must be installed and running. Port 6333 must be available and not already used by another service.
2. Python and `pip` must be available. A virtual environment is required to isolate package versions.
3. The WANDS CSV files are large enough that `data/` must be ignored by Git. Do not commit raw dataset files.
4. First FastEmbed model initialization downloads roughly 67 MB of quantized model data, according to model metadata in the supported-model source; the exact on-disk footprint may differ. **UNVERIFIED**: the download can be cached in this environment.
5. FastEmbed and Qdrant package versions can drift. Pin requirements after the first verified install.
6. Missing `product_description` must not be passed as `NaN`; normalize missing text to `""`. Missing numeric ratings may be normalized to `None` or omitted from the payload. Avoid embedding payload fields that are not part of `product_text`.
7. Upload payload size and memory use require batched upserts; do not construct the entire 42,994-point payload list in memory unnecessarily.
8. `create_collection` must not blindly run against an incompatible existing collection. Verify or recreate based on collection settings before indexing.
9. WANDS `product_id` values can be used as Qdrant point IDs only if the WANDS file is parsed as integers and no decimal parsing occurs.
10. Cosine collection distance assumes FastEmbed output vectors can be cosine-normalized. FastEmbed BGE output is designed for cosine-style retrieval; the collection must still use `Distance.COSINE`.
