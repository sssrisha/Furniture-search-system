# Furniture Search System

This project builds dense and hybrid search over the WANDS furniture product dataset.

## Person 2: vector and hybrid search

Install dependencies:

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

Place the WANDS files in `data/`:

- `data/product.csv`
- `data/query.csv`
- `data/label.csv`

Start Qdrant:

```powershell
docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant
```

The dense index is exposed by `dense.py`; Qdrant stores the collection locally in Docker.

## Run dense search

From the project root with the virtual environment active:

```powershell
python dense.py
```

This builds or verifies the full `products` collection. To search from Python:

```powershell
python -c "from dense import dense_search; print(dense_search('small couch for a reading corner', 10))"
```

## Reciprocal rank fusion

`hybrid.py` provides `rrf(rankings, k)` and `hybrid_search(query, k)`. The real hybrid search is pending `bm25.py` from Person 1.

```powershell
python -c "from hybrid import rrf; assert rrf([[10,20,30],[20,10,40]],3)==[10,20,30]; print(rrf([[10,20,30],[20,10,40]],3))"
```
