# DocuMind AI

A RAG application that Omar is turning into the assistant for a final-year project (PFE) on
content-based medical image retrieval (CBMIR). It must answer from the PFE articles and show the
source of each claim. Omar must be able to explain every part in an interview.

Plan (diagram, methods, roadmap 24 December 2026 to 13 January 2027):
https://claude.ai/artifact/KB4uxKGHxC8ycRPAxA1oj2

## How to work with Omar

- Write in short, simple English.
- Omar verifies each part before it is built. For each part: say what it does, compare the methods,
  recommend one with the reason, and say how it links to the other parts. Then wait for the yes.
- Order: test questions, reading PDFs, cutting text, embedding and reranking models, answers with a
  source for each claim, Apache Airflow, loading all articles, website pages, tests, README and
  interview preparation.
- Choose methods from measured results on the test questions, not from opinion.

## Rules that protect Omar's work

- The Zotero library (`C:\Users\jook\Zotero`) is the PFE work. Only copy from it. Never move, delete
  or change anything there. To read `zotero.sqlite`, copy it first.
- `data/` (article PDFs) and `.env` (API key, local password) stay out of git. The repository is on GitHub.
- Docker on this PC also holds another project, `flights-v2`. Omar agreed to stop it on 24 December 2026
  to free memory. Do not delete its containers, volumes or images. To start it again:
  `docker compose -p flights-v2 start`. It uses port 8000, so DocuMind uses `BACKEND_PORT=8010` in `.env`.
- The PC has 16 GB of RAM and no graphics card. Docker gets about 7.4 GB. Models run on the CPU.

## Where things are

- `backend/app/api/answer.py`: the full answer pipeline. Embed the question, search Qdrant (meaning)
  and BM25 (words), fuse the two lists, rerank, then ask Mistral.
- `backend/app/services/`: one file per step (extraction, chunking, embedding, qdrant, bm25, fusion,
  reranker, llm).
- `frontend/`: Next.js website. Read `frontend/AGENTS.md` before changing it.
- `data/articles/`: copies of the article PDFs. 68 of the 77 articles in Zotero have a PDF.
- `evaluation/datasets/pfe_cbmir_questions.json`: test questions with the expected article and page.
- `evaluation/results/`: measured results.

## Run it

Docker Desktop must be open.

```powershell
docker compose up -d --build
python scripts/load_articles.py --questions
python scripts/evaluate_pfe.py --name baseline
```

- API: http://localhost:8010/docs
- Website: `npm run dev` in `frontend/`, then http://localhost:3000. `frontend/.env.local` must hold
  `NEXT_PUBLIC_API_BASE_URL=http://localhost:8010`.
- Documents belong to the account that loaded them. The scripts create a local account the first
  time and write its login to `.env` (`DOCUMIND_EMAIL`, `DOCUMIND_PASSWORD`). Use it on the website.
- Tests: `docker compose exec backend pytest`
- The first question is slow because the models are downloaded and loaded then.

## Known problems, not fixed yet

- Mistral refuses requests (402, code 2314). Its Free mode has no API usage: the account needs pay-as-you-go
  with prepaid credits, or a paid plan. Checked in Mistral's documentation on 24 December 2026.
- The reranking model makes a search take about 9 seconds instead of 0.3 on this PC (about 50 for the first one after a restart).
- Text is cut every 500 words, without looking at sections or sentences.
- Processing a document twice leaves its old vectors in Qdrant.
- The Documents and Dashboard pages of the website are unfinished.
- There is no Airflow yet.

## Measured on 24 December 2026 (15 articles, 21 questions with an answer, 5 results per question)

| Search | Right article | Right page | Right page is the first result | Time |
|---|---|---|---|---|
| Without reranking | 21 | 20 | 12 | 0.3 s |
| With reranking | 21 | 20 | 15 | 9.1 s |

The questions are easy: most name the authors or the method. Add harder ones before choosing methods.
