# DocuMind AI: what is missing to be a real PFE assistant

Last update: 24 December 2026

**Goal:** an assistant that knows Omar's 77 articles on content-based (medical) image retrieval, answers with exact sources, and helps to write the PFE. Omar must be able to explain every part in an interview.

## 1. Where we are today

| Part | Status |
|---|---|
| Articles | 77 in Zotero, 68 have a PDF and are copied into `data/articles` |
| Loaded in the app | 15 at the first test. The other 53 come next |
| Search | By meaning and by keywords, then reranking |
| Written answers | Groq (free plan). Mistral stays in the code as a second choice |
| Test questions | 24, checked against the PDFs. 3 have no answer on purpose |

**First scores, with 15 articles (easy questions):**

| Measure | Result |
|---|---|
| Right article found | 21 of 21 |
| Right page in the 5 results | 20 of 21 |
| Right page first, without reranking | 12 of 21 |
| Right page first, with reranking | 15 of 21 |
| Good written answers | 23 of 24 |
| Time for one answer | about 43 seconds, of which about 38 for reranking |

## 2. What is missing

### A. To trust the answers
- [ ] **All the articles:** load the other 53, then add the 9 that have no PDF.
- [ ] **Better PDF reading:** tables lose their rows and columns today. Formulas and figures are not handled.
- [ ] **Better cutting of the text:** by section and paragraph, not every 500 words.
- [ ] **A source next to each claim:** article and page, so Omar can check it.
- [ ] **Harder test questions:** without author names, and some that need several articles.

### B. To use it every day
- [ ] **Faster answers:** reranking reads 50 pieces of text. Test fewer pieces and lighter models.
- [ ] **Same language as the question:** one French question got an English answer.
- [ ] **Safe reloading:** loading an article twice must replace the old data.
- [ ] **Finished website:** the Documents and Dashboard pages do not work yet.
- [ ] **Daily limit:** Groq's free plan allows about 35 to 40 questions a day.

### C. To really help with the PFE
These are new ideas. Omar chooses which ones to keep.
- [ ] **Article cards:** for each article, the year, method, dataset, scores and limits.
- [ ] **Compare articles:** for example, "compare the hashing methods and their mAP" as a table.
- [ ] **State of the art help:** group the articles by theme and show what is missing in the research.
- [ ] **References from Zotero:** give the citation in the format the PFE needs.
- [ ] **Follow-up questions:** check that the chat remembers the previous question.

### D. To be strong in interviews
- [ ] **Methods compared with numbers:** PDF reading, cutting, embeddings, reranking.
- [ ] **Apache Airflow:** automatic loading, retries, and Omar's approval step.
- [ ] **Quality checks:** more code tests (only 7 today) and a fix for the page that shows answers without making them safe first.
- [ ] **Project README, demo and interview questions.**

## 3. Order of work

Follow **ROADMAP_PRO.md**, in the same folder. It has the 9 steps, the comparison with other projects, and what Omar checks.

## 4. Needed from Omar now

1. Free disk space on C: (5.9 GB was left at the last check).
2. Say yes to start step 1 of the roadmap, the PDF reading comparison.
3. Add the 9 missing PDFs to Zotero when possible.
4. Send the project that inspires him.
5. Choose the PFE tools he wants from part C.

## 5. Rules

- Copy from Zotero only. Never change or delete anything there.
- Keep the articles and API keys out of GitHub and out of the chat.
- Choose methods from measured results.
- Take ideas from other projects, not their code.

**Full plan:** https://claude.ai/artifact/KB4uxKGHxC8ycRPAxA1oj2
