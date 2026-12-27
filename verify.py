"""Recompute retrieval metrics from saved ranks without a PDF, API or model."""
import csv
from pathlib import Path


def main():
    with Path(__file__).with_name("ranks.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10
    for method in ("BM25", "BGE", "RRF", "RRF+BGE"):
        ranks = [int(row[method]) for row in rows]
        assert all(rank in range(4) for rank in ranks)
        hits = sum(rank > 0 for rank in ranks)
        mrr = sum(1 / rank for rank in ranks if rank) / len(ranks)
        print(f"{method:10s} Hit@3 = {hits}/{len(ranks)}   MRR@3 = {mrr:.3f}")


if __name__ == "__main__":
    main()

