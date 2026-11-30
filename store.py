import psycopg
from fastembed import TextEmbedding
from pgvector import Vector
from pgvector.psycopg import register_vector

from config import DATABASE_URL
from ingest import chunk, load_jds


# This small model creates 384-number vectors locally for free.
embedding_model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")


def embed(text: str) -> Vector:
    # FastEmbed returns a vector for each piece of text.
    return Vector(next(embedding_model.embed([text])))


def connect() -> psycopg.Connection:
    # Register vector support so psycopg can send and receive embeddings.
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing from Streamlit secrets or .env.")
    connection = psycopg.connect(DATABASE_URL)
    register_vector(connection)
    return connection


def index_jds() -> int:
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS jd_chunks (
                    id serial PRIMARY KEY,
                    source text,
                    chunk text,
                    embedding vector(384)
                )
                """
            )
            cursor.execute(
                "SELECT pg_advisory_xact_lock(hashtext('ai_interviewer_jd_chunks'))"
            )
            cursor.execute("SELECT COUNT(*) FROM jd_chunks")
            existing_count = cursor.fetchone()[0]
            if existing_count:
                return existing_count

            jd_chunks = [
                (jd["source"], part)
                for jd in load_jds()
                for part in chunk(jd["text"])
            ]
            embeddings = [embed(part) for _, part in jd_chunks]
            cursor.executemany(
                "INSERT INTO jd_chunks (source, chunk, embedding) VALUES (%s, %s, %s)",
                [
                    (source, part, embedding)
                    for (source, part), embedding in zip(jd_chunks, embeddings)
                ],
            )
    return len(jd_chunks)


def search(query: str, k: int = 3) -> list[tuple[str, str]]:
    # Cosine distance ranks the chunks most relevant to the question.
    query_embedding = embed(query)
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT source, chunk
                FROM jd_chunks
                ORDER BY embedding <=> %s
                LIMIT %s
                """,
                (query_embedding, k),
            )
            return cursor.fetchall()


if __name__ == "__main__":
    count = index_jds()
    print(f"Stored {count} chunks.")
    for source, part in search(
        "what should a fresher know about RAG and vector databases"
    ):
        print(f"{source} | {part[:160]}")
