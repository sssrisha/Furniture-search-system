# Person 2 Search Implementation Plan

## Verification status

- [x] `.gitignore` and `README.md` committed to `main` as commit `5479ec8`.
- [x] Created `person2-search` branch.
- [x] Created Python 3.12 `.venv` and installed `pandas`, `fastembed==0.10.0`, and `qdrant-client==1.21.0`.
- [x] Downloaded `data/product.csv`, `data/query.csv`, and `data/label.csv`; confirmed shapes `(42994, 9)`, `(480, 3)`, and `(233448, 4)`.
- [x] Created `data.py` with only `load_products()` and `product_text(row)`.
- [x] Started Qdrant in Docker; `http://localhost:6333/healthz` returned `healthz check passed`.
- [x] Qdrant full-index count verified as exactly `42994`.
- [x] Repeated `build_index(limit=None)` returned `42994` and did not re-run embedding when the complete index existed.
- [x] Verified `dense_search(query, 10)` returns integer product IDs and printed names for the custom query and first four `data/query.csv` queries.
- [x] Created `hybrid.py` with `rrf(rankings, k)` and `hybrid_search(query, k)`.
- [x] `rrf` assertions passed for synthetic rankings.
- [x] Merged `origin/main` with unrelated histories; kept `origin/main`'s `data.py` and combined `.gitignore`.
- [x] Real `bm25.py` integration is available and remained unchanged.
- [x] Dense dev evaluation: `NDCG@10=0.6164653768511302`, `Recall@50=0.6224997663070546`, `p95_latency_ms=38.73856501741102`.
- [x] Hybrid dev evaluation: `NDCG@10=0.6941902186974579`, `Recall@50=0.6964694354346546`, `p95_latency_ms=113.41357500932646`.

1. [x] Create or restore `.gitignore` and `README.md` on `main`.
   - Verification: run `git status --short --branch` and confirm both files are present on `main`, then run `git log -1 --oneline` and confirm the commit exists.

2. [x] Commit `.gitignore` and `README.md` to `main`.
   - Verification: run `git add .gitignore README.md && git commit -m "Add project setup files"` (or the repository's chosen equivalent), then run `git show --stat --oneline HEAD` and confirm the commit contains only the intended setup files.
   - Verification: the `.gitignore` must ignore `data/`, `.venv/`, `venv/`, `__pycache__/`, `*.py[cod]`, model caches, and common local environment files.

3. [x] Create the `person2-search` branch from `main`.
   - Verification: run `git switch -c person2-search` and run `git branch --show-current`, which must print `person2-search`.

4. [x] Create a local virtual environment.
   - Verification: run `py -m venv .venv` on Windows, activate it, and verify `python -c "import sys; print(sys.executable)"` returns a path containing `.venv`.

5. [x] Add pinned or minimally bounded requirements.
   - Verification: `requirements.txt` contains `pandas`, `fastembed`, and `qdrant-client`, and no WANDS CSV appears in the requirements. Install with `python -m pip install -r requirements.txt`; verify imports with `python -c "import pandas, fastembed; from qdrant_client import QdrantClient; print('dependencies ok')"`.

6. [x] Create `data/` and place the WANDS files there.
   - Required files: `data/product.csv`, `data/query.csv`, and `data/label.csv`.
   - Verification: run `Get-ChildItem data` and confirm the three CSV files exist locally; run `git status --short` and confirm `data/` is ignored.

7. [x] Create `data.py` with only `load_products()` and `product_text(row)`.
   - `load_products()` must read `data/product.csv` with `sep="\t"` and return the DataFrame.
   - `product_text(row)` must concatenate `row["product_name"]` and `row["product_description"]` as `name + " " + description`, treating missing text as `""`.
   - Verification: import the module and assert `len(load_products()) == 42994`; assert missing-field behavior by passing synthetic rows to `product_text` and compare against the exact concatenated result.

8. [x] Start Qdrant in Docker on REST port `6333`.
   - Verification: run `docker run -d --name qdrant -p 6333:6333 -p 6334:6334 -v qdrant_storage:/qdrant/storage qdrant/qdrant`, or an equivalent persistent container command. Run `docker ps --filter name=qdrant` and confirm it is running, then open `http://localhost:6333/dashboard` or call `Invoke-RestMethod http://localhost:6333/healthz`.

9. [x] Implement `dense.py` with the fixed model and collection configuration.
   - Initialize `TextEmbedding(model_name="BAAI/bge-small-en-v1.5")`.
   - Use 384 dimensions and `Distance.COSINE`.
   - Use collection name `products`.
   - Verification: inspect `TextEmbedding.list_supported_models()` or initialize the model and assert the model dimension is `384`; use a dummy vector to verify collection creation parameters if practical.

10. [x] Implement batched index construction in `dense.py`.
   - Expose `build_index(limit=None)`.
   - Load products through `load_products()`.
   - Apply `limit` as a row count if not `None`.
   - Embed text with `passage_embed`.
   - Set point ID to integer `product_id`.
   - Set payload exactly to `product_name`, `product_class`, and `average_rating`.
   - Upsert with `wait=True` in batches.
   - Verification: call `build_index(limit=1000)` and use `count` or `scroll` to confirm exactly 1,000 points are present.

11. [x] Implement `dense_search(query, k)`.
   - Embed `query` with `query_embed`.
   - Call `client.query_points(collection_name="products", query=query_vector, limit=k, with_payload=False)`.
   - Return a Python `list[int]` containing only the matching point IDs.
   - Verification: run a dense search and assert `isinstance(results, list)`, `len(results) <= k`, every result is `int`, and each ID exists in the indexed collection.

12. [ ] Test dense indexing with 1,000 products.
   - Verification: run `build_index(limit=1000)` from a clean or known collection state, confirm a 1,000-point count, run at least one relevant query and at least one edge case with missing text, and confirm no exceptions and an integer-ID result list.
   - Tick this step only after all 1,000-product checks pass.

13. [x] Build the full index of 42,994 products.
   - Verification: run `build_index(limit=None)`, confirm collection count is `42994`, run several WANDS queries, and confirm returned IDs are integers within `0..42993`.
   - Tick this step only after the full-index checks pass.

14. [x] Full-index build and verification completed; no Person 1 BM25 implementation was modified.

15. [x] Implemented `hybrid.py` and integrated the real `bm25.py` module.
   - It must expose `hybrid_search(query, k)`.
   - Request the top 100 IDs from `bm25_search(query, 100)` and the top 100 IDs from `dense_search(query, 100)`.
   - For each result list, rank starts at 1 and reciprocal rank fusion score is `1/(60+rank)`.
   - Sum scores per product ID across both result lists; sort descending by score and return the top `k` IDs as `list[int]`.
   - Verification: use a synthetic query with known ranked lists and assert expected RRF ordering and tie handling; assert the function calls both retrievers and never writes or imports BM25 implementation code.
   - `bm25.py` belongs to Person 1 and must not be written or changed.
