# Hybrid RRF Dev Tuning

## Procedure

Used only the development split returned as the first value of `split_queries(load_queries())`; asserted `len(dev) == 300` before retrieval or evaluation. No test-split queries or metrics were used.

For each of the 300 unique dev queries, cached the top 100 BM25 IDs and top 100 dense IDs once (600 retrieval calls total). All 12 configurations were evaluated from that same cache with `evaluate.py`; BM25 weight remained 1.

## Results

| BM25 weight | Dense weight | RRF constant | NDCG@10 | Recall@50 |
|---:|---:|---:|---:|---:|
| 1 | 0.5 | 10 | 0.662927 | 0.689603 |
| 1 | 0.5 | 30 | 0.674983 | 0.690509 |
| 1 | 0.5 | 60 | 0.682313 | 0.685429 |
| 1 | 1 | 10 | 0.678383 | 0.685411 |
| 1 | 1 | 30 | 0.689582 | 0.691946 |
| 1 | 1 | 60 | 0.694190 | 0.696469 |
| 1 | 1.5 | 10 | 0.670675 | 0.677693 |
| 1 | 1.5 | 30 | 0.682761 | 0.680529 |
| 1 | 1.5 | 60 | 0.686561 | 0.681506 |
| 1 | 2 | 10 | 0.660891 | 0.670193 |
| 1 | 2 | 30 | 0.675177 | 0.670160 |
| 1 | 2 | 60 | 0.680740 | 0.672850 |

## Default decision

The best dev NDCG@10 is `0.694190` at BM25 weight 1, dense weight 1, and RRF constant 60. This equals the current default setting and does not beat it, so the default remains unchanged.
