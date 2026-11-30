# AI Interviewer — Final-Year Project Report

## 1. Abstract

AI Interviewer is a Streamlit-based mock interview application that accepts a job description and PDF resume. It extracts resume text with pypdf, splits stored job descriptions into overlapping chunks, and creates local 384-number embeddings with fastembed. The chunks and vectors are stored in Neon PostgreSQL using pgvector and retrieved by cosine similarity. Groq's openai/gpt-oss-120b model generates five questions and structured answer evaluations using a function tool. Python validates these results and saves session answers, scores, and missing concepts to PostgreSQL. The scorecard averages saved scores to an interview score out of 100 and compares the resume with the job description for match percentage, missing skills, and a project idea. Answer scores follow a fixed 0–10 rubric.

## 2. Problem Statement

Fresh graduates and job seekers commonly practise generic interview questions that do not reflect a particular vacancy or their own resume. They also lack a structured way to see whether an answer was relevant, what technical concepts it missed, and which skills they should add or demonstrate. The project addresses this by combining uploaded resume text, a pasted job description, retrieved job-description chunks, model-generated questions, strict answer scoring, database storage, and a final resume-and-interview scorecard in one browser-based workflow.

## 3. Objectives

- Extract readable text from an uploaded PDF resume.
- Retrieve relevant job-description chunks with local embeddings and pgvector similarity search.
- Generate exactly five questions tied to skills named in the supplied job description.
- Conduct a question-by-question text interview in the Streamlit interface.
- Store answer evaluations and produce an interview score, resume-job match, missing skills, and project suggestion.

## 4. System Architecture

```text
+---------------- Streamlit UI (app.py) ----------------+
| Resume PDF + job-description text -> interview flow   |
| Question display -> text answer -> final scorecard    |
+----------------------------+--------------------------+
                             |
                             v
+--------------------------- Python modules ------------+
| ingest.py: PDF text, JD loading, overlapping chunks   |
| questions.py: RAG context + Groq question generation  |
| interview.py: Groq answer tool + answer validation    |
| scorecard.py: saved-answer average + scorecard result |
+----------------------------+--------------------------+
             |                               |
             v                               v
+----------------------+       +------------------------+
| Groq API             |       | fastembed local model  |
| openai/gpt-oss-120b  |       | BAAI/bge-small-en-v1.5|
+----------+-----------+       +-----------+------------+
           |                               |
           +---------------+---------------+
                           v
+------------------ Neon PostgreSQL + pgvector --------+
| jd_chunks(source, chunk, 384-dimension embedding)    |
| answers(session_id, question, answer, score, gaps)    |
+------------------------------------------------------+
```

In one interview, `app.py` first asks the user to paste a job description and upload a PDF resume. At startup, `ensure_jd_indexed()` calls `store.index_jds()` to create and populate `jd_chunks` if it is empty. When the interview starts, `read_resume()` extracts the PDF text and `questions.generate_questions()` embeds the job description, searches the most relevant four stored chunks, and sends the job description, retrieved chunks, and resume to Groq for five questions. The app displays one question at a time. For each answer, `interview.evaluate_and_save()` asks Groq to call `save_interview_answer`, validates the returned score and gaps, and inserts the result into `answers`. After the last answer, `scorecard.build_scorecard()` loads that session's saved rows, calculates an average 0–10 score scaled to 100, and uses Groq to compare only the resume and job description. The app then displays the match percentage, missing skills, project idea, and question-by-question results.

## 5. Modules

**Ingest module (`ingest.py`).** `load_jds()` loads every text file from `data/jds`, `read_resume()` extracts and joins text from each PDF page, and `chunk()` divides text into 600-character pieces with a 100-character overlap. The file's standalone block also demonstrates loading JDs and parsing the sample resume.

**Store module (`store.py`).** `embed()` creates a 384-value `pgvector` vector with the local `BAAI/bge-small-en-v1.5` fastembed model, `connect()` opens a registered psycopg PostgreSQL connection, `index_jds()` creates `jd_chunks` and inserts JD chunks only when the table is empty, and `search()` ranks chunks by cosine distance. A module lock prevents concurrent initialization of the JD index for that database table.

**Question module (`questions.py`).** `generate_questions(jd_text, resume_text, n=8)` searches four relevant JD chunks, includes the pasted JD and resume in a Groq prompt, requests exactly `n` JSON objects with `question` and `skill`, strips optional Markdown fences, and validates the number and shape of returned questions. The Streamlit app requests five questions.

**Interview module (`interview.py`).** `evaluate_and_save(session_id, question, answer)` sends the question and answer to Groq with the `save_interview_answer` function tool. It enforces a 0–10 rubric, checks the tool call and argument types, creates the `answers` table when needed, and inserts the unchanged question and answer, score, gaps, and session ID.

**Scorecard module (`scorecard.py`).** `build_scorecard(session_id, jd_text, resume_text)` reads only answers matching the session, calculates `round(average_score * 10, 1)`, and requests a JSON scorecard comparing the resume and JD. It validates the match percentage, three to six missing skills, and project line, then returns interview score, match percentage, skills, project idea, and per-question rows.

**App module (`app.py`).** `ensure_jd_indexed()` caches `store.index_jds()` and initializes the Streamlit session. The app handles the Start, Interview, and Scorecard states, controls PDF upload and question progression, calls the interview and scorecard modules, and renders metrics and answer rows.

**Supporting modules.** `config.py` loads Groq, Gemini, and database settings from Streamlit secrets or `.env`; `_get_setting()` is used to read each setting and the application requires a Groq key and database URL where database operations occur. `main.py` defines a separate FastAPI app with `health()` and a Pydantic-backed `questions()` endpoint that returns three generic strings; it is not used by `app.py`. `ask.py` is a standalone command-line Groq query script rather than part of the browser interview. The `google-genai` package and `GEMINI_API_KEY` are present in configuration but are not used by the implemented answer or question modules.

## 6. Tech Stack

| Technology | Version | Use and reason |
|---|---:|---|
| Python | Environment: 3.12 in the local virtual environment | Runs the Streamlit UI, data processing, database code, and LLM integrations. |
| FastAPI | 0.165.0 | Provides a separate REST API in `main.py`; FastAPI is free to use and supports Pydantic request validation. |
| uvicorn | 0.55.0 | ASGI server entry point for the FastAPI application. It is used locally/development-side and has no fixed hosting charge. |
| Streamlit | 1.67.0 | Builds the browser UI and session state. Community Cloud provides a no-credit-card deployment route subject to its free plan. |
| Groq | 1.7.0 | Calls `openai/gpt-oss-120b` for questions, answer-tool results, and JSON scorecards; uses a free API key route subject to Groq quotas. |
| google-genai | 3.6.1 | Included in the environment and PRD, but the current implementation does not call Gemini. |
| psycopg[binary] | 3.3.9 | Opens Neon PostgreSQL connections and executes plain SQL inserts and similarity searches. |
| pgvector | 0.5.1 | Adds vector support for PostgreSQL and the Python `Vector` type. Neon can enable the extension on the free plan, subject to provider limits. |
| pypdf | 7.2.0 | Extracts text from uploaded PDF pages without a paid document service. |
| python-dotenv | 1.2.4 | Loads local environment variables from `.env`, keeping API keys outside source code. |
| httpx | 0.29.0 | Installed HTTP client dependency used by the Python ecosystem; no separate paid service is required. |
| fastembed | 0.9.1 | Runs `BAAI/bge-small-en-v1.5` locally to make 384-number embeddings, avoiding a paid embedding API. |

The implementation uses free/local components where possible: fastembed runs embeddings locally, Streamlit Community Cloud and Neon offer free tiers, and Groq uses a free API key. Usage remains limited by provider quotas and plan limits.

## 7. Database Design

**`jd_chunks`**

| Column | Type | Purpose |
|---|---|---|
| `id` | `serial PRIMARY KEY` | Unique chunk identifier |
| `source` | `text` | JD source filename |
| `chunk` | `text` | 600-character JD chunk, with overlap |
| `embedding` | `vector(384)` | fastembed vector for cosine similarity search |

**`answers`**

| Column | Type | Purpose |
|---|---|---|
| `id` | `serial PRIMARY KEY` | Unique answer identifier |
| `session_id` | `text` | Interview session identifier |
| `question` | `text` | Presented interview question |
| `answer` | `text` | Candidate's submitted answer |
| `score` | `int` | Groq evaluation from 0 to 10 |
| `gaps` | `text` | Missing concepts returned by the evaluator |
| `created_at` | `timestamptz DEFAULT now()` | Answer insertion time |

## 8. Test Cases

| Test case | Input | Expected result | Actual |
|---|---|---|---|
| Upload resume | Valid PDF from `data/sample_resume.pdf` | `read_resume()` returns non-empty text and the app starts the interview | PASS — extracted non-empty text |
| Generate questions | Job description and resume, `n=5` | Exactly five JSON objects with string `question` and `skill` fields | PASS — received five valid objects |
| Answer scored and saved | A relevant candidate answer and session ID | Tool result is valid; one matching row is inserted with a score and gaps | PASS — saved one answer with score and gaps |
| “I do not know” scored 0 | Question plus answer “I do not know” | Evaluation is 0–2 using the rubric, preferably 0, and the row is saved | PASS — score 0/10 and row saved |
| Scorecard computed | Several saved answers for one session | Interview score is the average answer score × 10, plus match, missing skills, project line, and per-question rows | PASS — score 25.0/100 and scorecard fields returned |
| Search returns relevant chunk | Query about RAG and vector databases | Search returns stored JD chunks ranked by cosine distance | PASS — found three relevant Evnek chunks |

All six tests passed with `python3 tests.py`. The script removed the two answer rows for its `test` session after the run.

## 9. Limitations

- Groq free-tier quotas, provider availability, and rate limits can stop requests or change model behavior.
- Neon and Streamlit Community Cloud free plans have resource, usage, and deployment limits.
- Groq output is not deterministic, so question phrasing and scorecard values can vary between runs.
- The scorecard and answer checks depend on model interpretation even though result shapes are validated.
- The local fastembed model and prompts are English-oriented; the implementation does not provide language detection or translated input/output.
- Resume extraction quality depends on whether the uploaded PDF contains machine-readable text.
- The FastAPI module is separate from the Streamlit application and does not provide the implemented interview pipeline.
- The project stores answer and session text in PostgreSQL; it has no authentication or multi-user account system.
- It performs text-only interviews and does not assess voice, video, or facial expression.

## 10. Future Scope

- Add voice capture and speech-to-text so candidates can answer verbally.
- Add interview history pages and session lookup for returning users.
- Replace or supplement fastembed with Gemini embeddings while preserving the 384-dimension database design or updating the table dimension.
- Add stronger automated tests and run them through a CI workflow.
- Add PDF handling improvements and multilingual support.
- Improve deployment configuration and provider-health handling.

## 11. References

- Streamlit: https://docs.streamlit.io/
- FastAPI: https://fastapi.tiangolo.com/
- Groq: https://console.groq.com/docs/overview
- fastembed: https://qdrant.github.io/fastembed/
- pgvector: https://github.com/pgvector/pgvector
- Neon: https://neon.com/docs
