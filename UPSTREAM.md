# Upstream and local changes

This demonstration includes selected modules from [linsh63/financial_research_assistant](https://github.com/linsh63/financial_research_assistant/tree/9aa17cfc5bc6add1d6abc426a00aec360d16c25d). The original Apache License 2.0 is included in [LICENSE](LICENSE).

- The subset under src/financial_report_rag supplies document records, PDF and table parsing, chunking and BM25 utilities. Package initializers have been simplified. Local changes in the parsing modules concern the association of captions and units with tables.
- The local lite/ implementation uses normalized NumPy vectors for dense retrieval. It adds reranking, aggregate-row handling, optional answer generation, financial checks and a FastAPI interface.
- The distribution includes selected validation tests, synthetic PDF generation, retrieval rankings and a script to recompute metrics. It omits model weights, original reports, credentials and caches.
