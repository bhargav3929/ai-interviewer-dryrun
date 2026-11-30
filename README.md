# AI Interviewer

AI Interviewer: An AI-powered mock interview platform that analyzes a candidate's resume and target job description, conducts personalized interviews, evaluates answers, and generates a job-readiness scorecard.

## Modules

- **Resume Parser:** Extracts structured information from uploaded PDF resumes.
- **Job Description Analyzer:** Identifies required skills and qualifications.
- **Embedding Module:** Converts job description chunks into vector embeddings.
- **RAG Retrieval Module:** Retrieves relevant job requirements using pgvector similarity search.
- **Question Generator:** Generates personalized interview questions using Gemini.
- **Interview Engine:** Manages the question-by-question interview flow.
- **Answer Evaluator:** Scores answers using a consistent evaluation rubric.
- **Function Calling Module:** Converts evaluation results into structured function arguments.
- **Database Module:** Stores interview questions, answers, scores, and skill gaps.
- **Scorecard Module:** Calculates and displays interview performance and job-readiness insights.

## Tech stack

- **Python:** FastAPI backend and Streamlit frontend
- **AI:** Google Gemini API, Gemini embeddings, and function calling
- **RAG:** Direct Python implementation
- **Database:** Neon PostgreSQL with pgvector and psycopg
- **PDF:** pypdf
- **Deployment:** Streamlit Community Cloud
