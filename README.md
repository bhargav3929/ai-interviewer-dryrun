# AI Interviewer

AI Interviewer is a beginner-friendly final-year project where a user pastes a job description and uploads a resume, receives interview questions tailored to the role, answers them in a browser-based interview, and gets a scorecard based on their answers.

## Modules

- **ingest** — Read the job description and extract text from the uploaded resume.
- **questions** — Generate role-specific interview questions.
- **interview** — Present questions in the browser and save each answer.
- **score** — Evaluate answers and create a scorecard.
- **api** — Provide backend endpoints with FastAPI.
- **ui** — Build the user interface with Streamlit.

## Free stack

- Python
- FastAPI
- Streamlit
- Gemini API free tier
- Neon Postgres + pgvector
- Streamlit Community Cloud
