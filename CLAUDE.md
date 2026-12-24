# DocuMind AI

A RAG application that Omar is turning into the assistant for a final-year project (PFE) on
content-based medical image retrieval (CBMIR). It must answer from the PFE articles and show the
source of each claim. Omar must be able to explain every part in an interview.

Plan (diagram, methods, roadmap 24 December 2026 to 13 January 2027):
https://claude.ai/artifact/KB4uxKGHxC8ycRPAxA1oj2

Professional roadmap, steps 0 to 9 until 31 January 2027: `docs/ROADMAP_PRO.md`. Its dates replace the 3-week
ones once Omar says yes to it. What is still missing for the PFE: `docs/README_PFE_ASSISTANT.md`.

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
  and BM25 (words), fuse the two lists, rerank, then ask the AI provider.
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

- Reranking takes about 38 of the 43 seconds of an answer on this PC. `answer.py` always compares 50 text
  pieces and ignores `RERANKER_CANDIDATE_LIMIT` (10 in `.env`).
- A French question can get an English answer.
- Sources are listed under the answer, but not linked to each claim.
- Text is cut every 500 words, without looking at sections or sentences.
- Processing a document twice leaves its old vectors in Qdrant.
- The Documents and Dashboard pages of the website are unfinished.
- There is no Airflow yet.

## AI provider

`LLM_PROVIDER` in `.env` is `groq` or `mistral`. Omar chose Groq on 24 December 2026 because it is free.
- Groq free limits for `openai/gpt-oss-120b`: 10 requests and 8,000 tokens a minute, 100 requests and 200,000
  tokens a day. That is about 35 to 40 questions a day. `llm_service.py` keeps requests under the limit and waits when told.
- Mistral's Free mode has no API usage (402, code 2314): it needs prepaid credit or a paid plan.

## Measured on 24 December 2026 (15 articles, 24 questions, 5 results per question)

| Search (21 questions with an answer) | Right article | Right page | Right page is first | Time |
|---|---|---|---|---|
| Without reranking | 21 | 20 | 12 | 0.3 s |
| Reranking 10 text pieces | 21 | 20 | 15 | 9.1 s |
| Reranking 50 text pieces (used for answers) | 21 | 21 | 16 | about 38 s |

Written answers with Groq, read and compared with the expected answers: 23 of 24 right, including the 3 "no answer"
questions. Question 9 was incomplete: it left out that time went up in part of both studies. Question 19 was asked
in French and answered in English.

The questions are easy: most name the authors or the method. Add harder ones before choosing methods.
