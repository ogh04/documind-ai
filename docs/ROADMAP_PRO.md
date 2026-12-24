# DocuMind AI: professional roadmap

Created: 24 December 2026. It extends the 3-week plan with ideas from four open-source RAG projects.

**Goal:** a professional RAG assistant for Omar's PFE on content-based (medical) image retrieval, which Omar can explain in an interview.
**Target end:** 31 January 2027, before the internship search in February. Dates are estimates and move with Omar's checks.

## 1. Compared with other projects

Based on what each project's own page says. "–" means the page does not mention it.

| Part | DocuMind today | RAGFlow | PaperQA2 | Kotaemon | Onyx | Step |
|---|---|---|---|---|---|---|
| Reads tables | No | Yes | Yes | Yes | – | 1 |
| Smart cutting | No, every 500 words | Yes | – | – | – | 2 |
| Meaning + keyword search | Yes | Yes | Yes | Yes | Yes | done |
| Reranking | Yes, but slow (about 38 s) | Yes | Yes | Yes | – | 3 |
| Exact sources | Partly, listed at the end | Yes | Yes, with pages | Yes, shown in the PDF | – | 4 |
| Hard questions in several steps | No | Yes | Yes | Yes | Yes | 5 |
| Automatic loading | No | Yes | – | – | Yes | 6 |
| Tools for the PFE | No | – | – | – | – | 7 |
| Complete website | Partly | Yes | – | Yes | Yes | 8 |
| Quality test | Partly, 24 easy questions | – | Yes | – | – | every step |

Sources: [RAGFlow](https://cdn.jsdelivr.net/gh/infiniflow/ragflow@main/README.md), [PaperQA2](https://raw.githubusercontent.com/Future-House/paper-qa/main/README.md), [Kotaemon](https://raw.githubusercontent.com/Cinnamon/kotaemon/main/README.md), [Onyx](https://raw.githubusercontent.com/onyx-dot-app/onyx/main/README.md)

## 2. How each step works

1. **Explain:** what the part does, the possible methods, the recommended one and why.
2. **Omar says yes.**
3. **Build and measure** on the same test questions, before and after.
4. **Omar checks** the result and chooses.
5. **Save:** the scores, the choice, and one interview question with its answer.

A step is finished only when its "Done when" is true.

## 3. The steps

### Step 0: Prepare (24 to 27 December)
- Finish loading the 68 articles and test the search again.
- Add 10 to 15 harder questions: no author names, some about tables, some that need several articles.
- Omar frees disk space: at least 20 GB on C:.
- **Done when:** the new questions are checked and today's scores are saved.

### Step 1: Read the PDFs well (28 to 31 December)
- Idea from: RAGFlow, PaperQA2.
- Compare today's reader with Docling, and MinerU for hard articles, on 5 articles.
- **Omar checks:** the tables against the original PDFs.
- **Done when:** one method is chosen from the results.

### Step 2: Cut the text well (1 to 3 January)
- Idea from: RAGFlow.
- Compare 500 words with cutting by section and paragraph, in 2 or 3 sizes.
- Loading an article twice must replace the old data.
- **Done when:** the best score is chosen and old copies are gone.

### Step 3: Better and faster search (4 to 7 January)
- Compare embeddings: multilingual-e5-small, BGE-M3, Qwen3-Embedding-0.6B.
- Compare rerankers: bge-reranker-base, bge-reranker-v2-m3, and fewer pieces than 50.
- **Done when:** the right page is found as often as before or more, and an answer takes under 15 seconds (first goal, to confirm on this PC).

### Step 4: Exact sources (8 to 11 January)
- Idea from: PaperQA2, Kotaemon.
- Put the article and page next to each claim. A click opens the PDF at that page.
- Answer in the language of the question.
- **Omar checks:** the cited pages of 10 answers.
- **Done when:** the 10 answers have correct sources.

### Step 5: Hard questions (12 to 14 January)
- Idea from: PaperQA2, RAGFlow, Kotaemon.
- Split a hard question into small ones, search each one, then write one answer.
- Check that the chat remembers the previous question.
- **Done when:** the questions that need several articles get better scores.

### Step 6: Airflow (15 to 19 January)
- Idea from: Onyx.
- Pipeline: new PDF, read, cut, embed, Omar approves, add to the search.
- Test a good file, a broken file and the same file twice.
- Load all the articles again with the chosen methods.
- **Done when:** one article goes from start to finish, and all articles are loaded.

### Step 7: Tools for the PFE (20 to 24 January)
This is what makes DocuMind different.
- Article cards: year, method, dataset, scores, limits.
- Compare several articles in one table.
- Help with the state of the art, by theme.
- References from Zotero.
- **Done when:** Omar uses them for a real part of the PFE.

### Step 8: Website, security, tests (25 to 28 January)
- Finish the Documents and Dashboard pages.
- Fix the page that shows answers without making them safe first.
- Follow time, errors and cost of each answer. Add code tests.
- **Done when:** Omar can use everything like a new user, and the tests pass.

### Step 9: Interview (29 to 31 January)
- README on GitHub with the diagram and the before/after scores.
- Short demo and practice interview.
- **Done when:** Omar explains each part in his own words.

## 4. Scores

| Date | What changed | Right page in 5 | Right page first | Good answers | Time |
|---|---|---|---|---|---|
| 24 December 2026 | Start, 15 articles, 24 easy questions | 20 of 21 | 15 of 21 (reranking 10 pieces) | 23 of 24 | about 43 s |

## 5. Limits to remember

- PC: 16 GB of RAM, no dedicated graphics card, little disk space.
- Groq's free plan: about 35 to 40 questions a day, so big tests may need more than one day.
- Copy from Zotero only, and never change it. Articles and keys stay out of GitHub.
- Take ideas from other projects, not their code.
