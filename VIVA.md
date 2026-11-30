# Viva Questions and Answers

### 1. What is RAG, and why not just use ChatGPT?

I use Retrieval-Augmented Generation to find relevant job-description text and give it to the language model with the resume. This helps the questions match the job instead of relying only on general knowledge. A general ChatGPT conversation would not automatically search this project's job-description database or save interview scores.

### 2. Why did you not fine-tune a model?

I did not fine-tune because the project needs to use the current job description and resume, which can change for every interview. Retrieval lets me provide that information at request time without training a model. It is also simpler and cheaper for this small project.

### 3. What is an embedding?

I use an embedding to turn text into a list of numbers that represents its meaning. This project uses FastEmbed with `BAAI/bge-small-en-v1.5` to make 384-number vectors. Texts with related meaning can have vectors that are close to each other.

### 4. How does similarity search work?

I turn the search query into an embedding using the same local model as the stored job-description chunks. PostgreSQL with pgvector orders chunks by cosine distance using the `<=>` operator. I take the closest chunks and add them to the question-generation prompt.

### 5. Why did you choose PostgreSQL with pgvector?

I can keep normal interview records and vector embeddings in the same PostgreSQL database. Neon provides the hosted PostgreSQL database, and pgvector adds vector storage and similarity search. This keeps the project architecture small instead of adding a separate vector database.

### 6. What is a chunk, and why is it 600 characters?

I call each shorter piece of a job description a chunk, and I embed and search those pieces rather than one long document. My code uses 600 characters with a 100-character overlap, so nearby text is less likely to lose context at a boundary. This is a simple fixed setting in the project, not a result of a tuning experiment.

### 7. What happens if the answer is not in the job-description bank?

I still send the user's pasted job description and resume to the question generator. The retrieval step searches the stored bank and returns the nearest chunks, even when none is an exact match. The code does not have a special “no match” fallback, so the closest retrieved text may be less useful.

### 8. How do you reduce hallucination?

I ask the model to tie interview questions to skills explicitly named in the supplied job description. I also validate the question count and fields, check evaluation scores against the 0–10 range, and validate the scorecard fields. These checks reduce bad output shapes, but they cannot guarantee that every model-generated statement is correct.

### 9. What is function calling, and why does the model not write to the database?

I give the model a function schema named `save_interview_answer` so it returns a structured question, answer, score, and gaps. Python checks those values and then runs the SQL insert itself. The model returns arguments; it does not receive a database connection or execute SQL.

### 10. What does the project cost?

I use FastEmbed locally, so the embedding step does not call a paid embedding API. The README describes free routes for Streamlit Community Cloud, Neon, and a Groq API key, all subject to their quotas and plan limits. The README gives no dollar prices or quota numbers, so I cannot claim a specific monthly cost or allowance.

### 11. Where is it deployed, and what happens when it sleeps?

I target Streamlit Community Cloud for the browser app and Neon for PostgreSQL, as described in the README. If a free hosted app sleeps after inactivity, the next visit may take longer while it wakes up. The project does not promise continuous uptime, and Neon has its own plan limits.

### 12. How do you keep API keys safe?

I load settings from Streamlit secrets when the app is running in Streamlit, or from a local `.env` file during development. The `.gitignore` excludes `.env` and Streamlit's local secrets file, so I do not put those values in source code. I would rotate a key if it were ever exposed.

### 13. How would you scale this project?

I would first add user authentication, request limits, and better monitoring because the current app has no account system. I would then use database connection pooling and suitable pgvector indexes as the data grows. I would also measure model latency and quotas before adding workers or changing providers.

### 14. What did you learn from this project?

I learned how to connect PDF text extraction, chunking, embeddings, vector search, an LLM, and a database in one workflow. I also learned that model output needs validation before I use it or save it. Finally, I learned to keep the scoring rules and database writes in Python rather than trusting free-form model text.

### 15. How is this kind of system used in industry?

I can use this design as a practice tool that compares a candidate's resume with a role and creates focused interview questions. The same retrieval pattern is useful when an application needs answers grounded in its own documents. I would treat this project as an aid, not an automated hiring decision, and would add privacy, fairness, and human review before using it with real candidates.
