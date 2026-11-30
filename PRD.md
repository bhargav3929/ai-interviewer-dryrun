# PRD — AI Interviewer

AI Interviewer – Personalized AI Mock Interview Platform

1. Project Name and One-Line Description

AI Interviewer: An AI-powered mock interview platform that analyzes a candidate's resume and target job description, conducts personalized interviews, evaluates answers, and generates a job-readiness scorecard using LLMs, RAG, and function calling.

2. Problem It Solves

Fresh graduates often prepare for interviews using generic questions without understanding what a specific job requires. They also struggle to identify missing skills and evaluate their interview performance.

AI Interviewer provides personalized interview practice, structured answer evaluation, job-skill gap analysis, and actionable resume improvement suggestions.

3. Users

Final-year college students preparing for placements.
Freshers applying for IT and AI engineering jobs.
Job seekers preparing for specific technical roles.

4. Features (Build Order: MVP First)

Resume Upload: Upload a PDF resume and extract its text.
Job Description Input: Paste a target job description.
Document Processing: Extract skills, qualifications, projects, and experience from both documents.
Vector Embeddings and RAG: Generate embeddings and store job description chunks in Neon PostgreSQL using pgvector. Retrieve relevant context for personalized questions.
Question Generation: Generate 5–10 technical and behavioral questions based on the job description and resume.
Browser-Based Interview: Display one question at a time through Streamlit and collect text answers.
AI Answer Evaluation: Evaluate correctness, relevance, technical depth, and clarity using Gemini.
Function Calling and Answer Storage: Use Gemini function calling to produce structured answer records containing question, answer, score, and identified gaps. FastAPI validates and saves each record to PostgreSQL.
Final Scorecard: Display interview score, job-match percentage, missing skills, answer-wise feedback, and improvement suggestions.
Resume Improvement Suggestion: Generate one suggested project line that could demonstrate a missing skill, clearly labelled as a project idea to implement.

5. Modules (One Line Each)

Resume Parser: Extracts structured information from uploaded PDF resumes.
Job Description Analyzer: Identifies required skills and qualifications.
Embedding Module: Converts job description chunks into vector embeddings.
RAG Retrieval Module: Retrieves relevant job requirements using pgvector similarity search.
Question Generator: Generates personalized interview questions using Gemini.
Interview Engine: Manages the question-by-question interview flow.
Answer Evaluator: Scores answers using a consistent evaluation rubric.
Function Calling Module: Converts evaluation results into structured function arguments.
Database Module: Stores interview questions, answers, scores, and skill gaps.
Scorecard Module: Calculates and displays interview performance and job-readiness insights.

6. Tech Stack (Fixed – Free Tier Only)

Layer	Technology
Programming Language	Python
Backend API	FastAPI
Frontend / UI	Streamlit
LLM	Google Gemini API (free tier)
Embeddings	Gemini Embedding API (free tier, subject to availability)
AI Integration	Gemini Function Calling
RAG Framework	Direct Python implementation
Vector Database	Neon PostgreSQL + pgvector
PDF Parsing	pypdf
Database Access	psycopg (plain SQL)
Data Validation	Pydantic
Code Repository	GitHub
Deployment	Streamlit Community Cloud

Infrastructure constraints: No paid APIs, no credit card-dependent services, no n8n, no paid hosting, and no self-managed servers. Use available free-tier quotas and verify provider eligibility and limits before deployment.

7. Data That Will Be Stored

Interview session ID and session metadata.
Uploaded resume text and extracted skills.
Job description text and extracted requirements.
Job description chunks and their embedding vectors.
Generated interview questions.
Each submitted answer.
Individual answer score and evaluation feedback.
Missing concepts and skill gaps.
Overall interview score and job-match percentage.
Suggested resume project improvement.
Interview creation and completion timestamps.

8. What Is Out of Scope

Video interviews and facial expression analysis.
Voice-based interviews and speech recognition.
Custom LLM training or fine-tuning.
Paid APIs and infrastructure.
Job application automation.
Human interviewer integration.
Multi-user enterprise administration.
Guaranteed job placement predictions.

9. How Success Is Measured

Successfully extract information from PDF resumes and job descriptions.
Generate at least five relevant job-specific questions.
Retrieve relevant job description chunks using vector similarity search.
Conduct a complete question-by-question interview.
Save every answer as structured data through Gemini function calling and FastAPI.
Generate individual answer scores and meaningful feedback.
Produce a scorecard with match percentage, missing skills, and an actionable project suggestion.
Successfully deploy the complete application using Streamlit Community Cloud and free-tier services.

10. A 5-Day Build Plan

Day	Tasks	Deliverable
Day 1	Set up Python, FastAPI, Streamlit, Neon PostgreSQL, and PDF parsing.	Working project foundation.
Day 2	Implement Gemini integration, embeddings, pgvector storage, and RAG retrieval.	Job analysis and context retrieval.
Day 3	Implement personalized question generation and Streamlit interview interface.	Functional mock interview.
Day 4	Implement answer evaluation, Gemini function calling, structured database storage, and scorecard.	Complete AI evaluation pipeline.
Day 5	Integrate, test, fix errors, document, and deploy using GitHub and Streamlit Community Cloud.	Deployed end-to-end MVP.

Final Deliverable: A deployed AI Interviewer demonstrating practical knowledge of LLM integration, RAG, vector databases, Gemini function calling, structured outputs, REST APIs, Python, and PostgreSQL.

Recommended architecture

This is the architecture I recommend implementing:

Streamlit UI

Resume upload · Job description · Interview · Scorecard

FastAPI Backend

API endpoints · Validation · Session management · Database operations

Gemini API

LLM · Embeddings · Function calling

Neon PostgreSQL

Interview records · pgvector · Scores

Structured Interview Scorecard

Match percentage · Answer scores · Skill gaps · Project suggestion

Important implementation decisions

Function calling: Define a function such as save_interview_answer(question, answer, score, gaps). Gemini requests the function call; your FastAPI application validates its arguments and executes the database insert.

RAG: Store job description chunks and their embeddings in pgvector. Retrieve relevant chunks for each question rather than repeatedly sending the entire document.

Scoring: Use a fixed 0–10 rubric for every answer. Calculate the final interview score from the saved answer scores.

Match percentage: Calculate this separately from interview performance. It should measure demonstrated resume skills against required job skills, not simply reuse the interview score.

Privacy: Keep API keys in Streamlit secrets/environment variables, never in GitHub. Avoid retaining uploaded resumes longer than necessary.

One technical caveat: Free-tier API availability, quotas, model names, and deployment limits can change. Verify the current Gemini embedding model and function-calling support before locking dependencies. Also, Streamlit Community Cloud and Neon free plans have resource and usage limits.

My recommendation is to make RAG + Gemini Function Calling + pgvector the three standout technical components in your project demonstration. These give you concrete AI engineering concepts to explain in interviews, rather than presenting the project as just another chatbot.
