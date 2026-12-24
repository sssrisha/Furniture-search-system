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
