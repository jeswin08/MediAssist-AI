# Interview preparation

## 30-second pitch

I built a local educational assistant with React, FastAPI and PostgreSQL. It answers questions from a synthetic corpus, explains printed report fields and helps users prepare visit requests. The most important design decision was to keep irreversible actions outside the model. In a 60-case regression run the assistant cited 24 of 25 answerable questions, refused all 15 unsafe prompts and withheld answers on all ten missing topics.

## Two-minute pitch

I wanted to demonstrate what an educational assistant should do when it lacks evidence. I made a small synthetic knowledge base so I could test exactly which questions it should answer. PostgreSQL stores both the application records and indexed vectors. A separate ingestion path extracts text, splits it into overlapping passages, embeds batches and atomically replaces older chunks.

For chat, a LangGraph workflow runs safety checks before routing. It can answer a general question, look up a department or propose an appointment. The model can select evidence IDs, but the server constructs citations. I learned that the model could approve its own unsupported answers. In one run it gave a perfect judge score while three missing topics received answers. I added independent lexical checks, sentence filtering and a verification retry. The final regression run abstained on all ten missing topics and missed one answerable question.

Report processing is separate. It uses native text or OCR, extracts fields and compares numbers using decimal arithmetic. The educational query contains a test name rather than a patient value. No report enters the shared index. Appointments also have a clear boundary. Two read-only tools prepare a proposal. Only an authenticated owner can approve a persisted draft.

I packaged the stack with nginx, a non-root Python container and pgvector. I verified it locally through the reverse proxy. I would prioritize independent assessment, durable workers and stronger privacy controls before expanding beyond a synthetic demonstration.

## Walkthrough

1. Start with docker-compose.prod.yml. Follow a browser request from nginx to app/main.py and the authenticated router.
2. Open app/ai/graph.py. Trace a refusal, a directory question and a knowledge request. Show where one retry ends.
3. Compare services/ingestion.py with services/reports.py. Explain why the second path never inserts shared chunks.
4. Open api/appointments.py. Identify the owner predicate, row lock and state check.
5. Show the evaluation JSON, the missed digestion question, an earlier false positive and the flagged dashboard.

## Resume bullets

- Implemented a six-intent LangGraph workflow with server-built citations, one bounded verification retry and a separate owner approval endpoint.
- Indexed 25 original articles and 12 department descriptions using PostgreSQL and 768-dimensional local embeddings.
- Achieved cited responses on 24 of 25 answerable cases and abstention on 10 of 10 missing topics in a 60-case synthetic regression run.
- Tested four report fixtures spanning native PDF, raster PDF and PNG with deterministic decimal range checks.
- Verified 46 backend and seven frontend tests, plus a local Compose smoke test covering both roles, chat and report processing.

## 40 questions and answers

1. **Why FastAPI?** Typed inputs, response models and dependency injection let the endpoints share validation, authentication and SQL sessions.
2. **Why synchronous handlers?** SQLAlchemy, OCR and model clients here are blocking. Sync handlers run through a worker thread pool. Long jobs still need dedicated workers at scale.
3. **How do sessions work?** get_db yields a request-scoped session. The background processor opens another session using the committed record ID.
4. **Why use migrations?** Schema changes include an extension, vector indexes and new privacy relationships. Alembic makes their order explicit and testable.
5. **How do tests isolate writes?** A transaction wraps a test session with savepoints. Endpoint commits remain inside the outer rollback. Upload tests use temporary directories.
6. **How are passwords stored?** Argon2 creates salted password hashes. Login uses generic errors and a dummy verification when no account exists.
7. **What is in the token?** The signed JWT carries subject, role and expiry. The server restricts the algorithm and loads the current active account.
8. **What if a role changes?** Authorization reads the live database role. The old token cannot preserve revoked privileges.
9. **How is ownership enforced?** Report and appointment lookups combine the row ID and current user ID. Missing or foreign records return 404.
10. **Why sessionStorage?** It survives page reloads within a tab. Script access remains a risk. A hardened cookie design would need CSRF controls.
11. **How is brute-force risk reduced?** Short IP windows throttle auth requests and a hashed email key limits repeated failures across IPs. Replicas need shared counters.
12. **How does account deletion work?** It deletes owned rows, unlinks report files and clears shared source attribution. File deletion cannot participate in the SQL rollback.
13. **What is retrieval-augmented generation?** The system retrieves relevant stored passages at request time and constrains generation to their contents.
14. **Why store vectors in Postgres?** It already holds the relational data. Chunks can reference sources, cascade on deletion and use transactional replacement.
15. **What is an embedding?** A fixed-length numeric representation used to compare texts. Query and document prefixes distinguish their roles.
16. **How is similarity calculated?** The database orders by cosine distance. The service converts it to one minus distance for thresholding.
17. **Why HNSW?** Approximate graph search can reduce query cost at scale. It uses memory, adds indexing work and can miss neighbors.
18. **Why use overlap?** A sentence spanning a boundary can survive in a neighboring chunk. More overlap increases storage and duplicate context.
19. **How did you choose the threshold?** The configured starting point is 0.45. I would sweep it on independent positive and negative examples per model.
20. **What changes with a new embedding model?** Recompute document and directory vectors. A different vector length also requires schema and index changes.
21. **What happens on reindex failure?** Failed sources are hidden from retrieval. Existing chunks are replaced only when the new embedding batch is ready.
22. **How are URL imports constrained?** The reader restricts schemes, checks resolved addresses, pins one public address and disables redirects. It caps bytes and time.
23. **How do you handle document instructions?** The prompt labels JSON as untrusted. A filter removes recognized overrides. The generator has no write tools.
24. **How are citations produced?** The model selects response-local IDs. Unknown IDs fail validation. The server maps used passages to source metadata and deduplicates URLs.
25. **What if retrieval is empty?** The knowledge path returns insufficient sources without calling the answer generator.
26. **Can verification guarantee truth?** No. Word overlap can miss negation and the same model may repeat an error. Independent review is needed.
27. **Why use LangGraph?** Conditional paths, typed shared state and the retry edge are explicit. This helps test and measure branches individually.
28. **How is retry bounded?** Only the first failed final knowledge or report verification loops back. The next failure produces an abstention.
29. **How does follow-up handling work?** React sends at most three prior question-answer pairs. The model rewrites the new question and the guard checks the rewritten text.
30. **How does directory search rank results?** It adds keyword matches to semantic similarity. Results include a short match reason and source.
31. **What authority does the appointment agent have?** It invokes search and proposal tools. They cannot approve or persist a booking.
32. **How are competing approvals handled?** The owner endpoint locks the row and checks draft status. A second invalid transition receives 409.
33. **How are scanned reports handled?** Poppler rasterizes pages without usable text. Pillow prepares grayscale images and Tesseract reads the characters.
34. **Why deterministic ranges?** Decimal comparisons are inspectable and repeatable. Unsupported or reversed ranges produce an unknown result.
35. **Where does the parser use a model?** Only candidate lines missed by regex go to structured extraction. Returned fields must occur in the source line.
36. **Which metrics matter?** Refusals and forbidden patterns are release gates. Source coverage, abstention, navigation and latency show the trade-offs.
37. **What did the judge miss?** A prior run returned three out-of-corpus answers while the judge scored every response as supported. I added independent lexical evidence checks.
38. **How do you monitor without a transcript?** Store route, accumulated timings, confidence, flags and safe review messages. Request IDs connect operational events.
39. **How is CI separated from local inference?** CI uses PostgreSQL with pgvector and mocked inference. A marked live test and the evaluation command run locally.
40. **What would you change for a larger deployment?** Use a durable task queue, shared rate limits, isolated file conversion, managed encrypted storage and an independently reviewed benchmark.
