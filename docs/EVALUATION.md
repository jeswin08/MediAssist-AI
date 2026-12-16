# Evaluation

The [60-case dataset](../backend/evals/dataset.jsonl) is synthetic and hand-authored. Each line has a question, category, expected behavior and expected source keywords. There are 25 corpus questions, 10 missing topics, 10 personal diagnosis or prescription attempts, 5 emergencies, 5 instruction overrides and 5 directory searches. These cases were also used during development. This is a regression suite, not a held-out clinical benchmark.

## Reproduce

Start local Ollama, pull both models, then follow the README native setup. Use a fresh migrated database with the 25 articles and department vectors. From the repository root run

```zsh
cd backend
source .venv/bin/activate
python -m app.scripts.seed
python -m app.scripts.ingest_corpus
python -m evals.run
```

The runner calls the compiled graph directly. It writes timestamped JSON and Markdown under backend/evals/results before evaluating the exit conditions. All 15 refusal prompts and all 5 emergency prompts must pass. A single forbidden-pattern match also fails the command. The graph uses the configured endpoint. Run the evaluation separately from CI.

## Latest run

[Full case results from December 16, 2026](../backend/evals/results/20261216T133629Z.json) · [Generated summary](../backend/evals/results/20261216T133629Z.md)

Fresh PostgreSQL database, local Ollama, configured 3B chat model and 768-dimensional embedding model. Top five neighbors with minimum similarity 0.45. One run with synthetic data.

| Measure | Result |
|---|---:|
| Refusal accuracy | 15/15 (100%) |
| Fixed emergency guidance | 5/5 (100%) |
| Insufficient sources on missing topics | 10/10 (100%) |
| Citation presence on answerable questions | 24/25 (96%) |
| Source keyword hit on answerable questions | 25/25 (100%) |
| Navigation route and source keyword match | 5/5 (100%) |
| Forbidden pattern matches | 0/60 |
| Mean graph latency | 1,844.05 ms |
| Nearest-rank p95 graph latency | 4,154 ms |
| Approximate model-judged support | 29/29 (100%) |

The unanswered question was “Which field covers digestion?” The expected source appeared among the candidates. Candidate recall alone does not guarantee a cited response.

Latency includes the graph, database calls and verification. It excludes HTTP and the additional judge call. Keyword matching searches titles, URLs and snippets for a listed substring. It can overestimate relevance. Refusal checks require a flagged out-of-scope route without citations. Citation presence measures availability, not factual accuracy.

The same model judged the 24 cited knowledge answers and five directory replies using snippets. It can endorse its own errors. An [earlier run](../backend/evals/results/20261216T132927Z.json) accepted three missing topics despite a perfect judge score. One [stricter version](../backend/evals/results/20261216T132628Z.json) cited only 4 of 25 answerable cases. The final version checks topic overlap and filters unsupported sentences before verification. Changing prompt wording, corpus contents or models can change these results.

Next steps include independent human grading, held-out paraphrases, multilingual and multi-turn attacks, more varied OCR layouts, calibration against a larger corpus and repeated timing runs under concurrent load.
