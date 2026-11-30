"""Run the six integration checks listed in REPORT.md without pytest."""

from pathlib import Path

import psycopg

import interview
import questions
import scorecard
import store
from config import DATABASE_URL
from ingest import DATA_DIR, read_resume


SESSION_ID = "test"
JD_PATH = DATA_DIR / "jds" / "evnek_junior_generative_ai_engineer.txt"
RESUME_PATH = DATA_DIR / "sample_resume.pdf"


def delete_test_rows() -> int:
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing.")
    with psycopg.connect(DATABASE_URL) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT to_regclass('answers')")
            if cursor.fetchone()[0] is None:
                return 0
            cursor.execute(
                "DELETE FROM answers WHERE session_id = %s",
                (SESSION_ID,),
            )
            return cursor.rowcount


def one_line_error(error: Exception) -> str:
    return f"{type(error).__name__}: {str(error).splitlines()[0]}"


def main() -> int:
    results: list[tuple[str, bool, str]] = []
    resume_text = ""
    jd_text = ""
    setup_error = ""

    try:
        delete_test_rows()
    except Exception as error:
        setup_error = one_line_error(error)

    def run_case(name: str, check) -> None:
        try:
            results.append((name, True, check()))
        except Exception as error:
            results.append((name, False, one_line_error(error)))

    def upload_resume() -> str:
        nonlocal resume_text
        resume_text = read_resume(RESUME_PATH)
        if not resume_text.strip():
            raise AssertionError("PDF text was empty.")
        return f"extracted {len(resume_text)} characters from {RESUME_PATH.name}"

    def generate_five_questions() -> str:
        nonlocal jd_text
        if not resume_text.strip():
            raise AssertionError("resume text is unavailable.")
        jd_text = Path(JD_PATH).read_text(encoding="utf-8")
        store.index_jds()
        generated = questions.generate_questions(jd_text, resume_text, n=5)
        if len(generated) != 5 or any(
            not isinstance(item.get("question"), str)
            or not isinstance(item.get("skill"), str)
            for item in generated
        ):
            raise AssertionError("expected five question/skill objects.")
        return "received five question/skill objects"

    def answer_scored_and_saved() -> str:
        if setup_error:
            raise RuntimeError(f"could not isolate session rows: {setup_error}")
        question = "How would you build a RAG pipeline for a job description?"
        answer = (
            "I would split the document into overlapping chunks, embed them, "
            "store vectors, retrieve the closest chunks for a query, and give "
            "that context to the language model."
        )
        evaluation = interview.evaluate_and_save(SESSION_ID, question, answer)
        if not 0 <= evaluation["score"] <= 10 or not isinstance(evaluation["gaps"], str):
            raise AssertionError("evaluation did not match the answer rubric shape.")
        with psycopg.connect(DATABASE_URL) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT count(*) FROM answers
                    WHERE session_id = %s AND question = %s
                      AND answer = %s AND score BETWEEN 0 AND 10
                    """,
                    (SESSION_ID, question, answer),
                )
                if cursor.fetchone()[0] != 1:
                    raise AssertionError("expected one matching saved answer row.")
        return f"saved one answer with score {evaluation['score']}/10 and gaps"

    def unknown_answer_scored_and_saved() -> str:
        if setup_error:
            raise RuntimeError(f"could not isolate session rows: {setup_error}")
        question = "What is cosine similarity used for in vector search?"
        answer = "I do not know."
        evaluation = interview.evaluate_and_save(SESSION_ID, question, answer)
        if not 0 <= evaluation["score"] <= 2:
            raise AssertionError(f"expected score 0-2, received {evaluation['score']}.")
        with psycopg.connect(DATABASE_URL) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT count(*) FROM answers
                    WHERE session_id = %s AND question = %s AND answer = %s
                      AND score BETWEEN 0 AND 2
                    """,
                    (SESSION_ID, question, answer),
                )
                if cursor.fetchone()[0] != 1:
                    raise AssertionError("expected one matching low-score answer row.")
        return f"saved the answer with score {evaluation['score']}/10"

    def scorecard_computed() -> str:
        result = scorecard.build_scorecard(SESSION_ID, jd_text, resume_text)
        rows = result["per_question"]
        if len(rows) < 2:
            raise AssertionError("expected several saved answers in the scorecard.")
        expected = round(sum(row["score"] for row in rows) / len(rows) * 10, 1)
        if result["interview_score"] != expected:
            raise AssertionError("interview score did not match the saved-answer average.")
        if not 0 <= result["match_percent"] <= 100:
            raise AssertionError("match percentage was outside 0-100.")
        if not 3 <= len(result["missing_skills"]) <= 6 or not result["project_line"]:
            raise AssertionError("missing skills or project idea was invalid.")
        return (
            f"score {result['interview_score']}/100 from {len(rows)} answers; "
            "match, skills, and project idea returned"
        )

    def relevant_search_result() -> str:
        store.index_jds()
        matches = store.search("RAG and vector databases", k=10)
        evnek_matches = [
            (source, text)
            for source, text in matches
            if source == JD_PATH.name
            and ("rag" in text.lower() or "vector" in text.lower())
        ]
        if not evnek_matches:
            raise AssertionError("no relevant Evnek JD chunk was returned.")
        return f"found {len(evnek_matches)} relevant Evnek chunk(s) in {len(matches)} results"

    try:
        run_case("Upload resume", upload_resume)
        run_case("Generate questions", generate_five_questions)
        run_case("Answer scored and saved", answer_scored_and_saved)
        run_case('"I do not know" scored 0', unknown_answer_scored_and_saved)
        run_case("Scorecard computed", scorecard_computed)
        run_case("Search returns relevant chunk", relevant_search_result)
    finally:
        try:
            removed = delete_test_rows()
            cleanup = (True, f"removed {removed} row(s) for session '{SESSION_ID}'")
        except Exception as error:
            cleanup = (False, one_line_error(error))

    for name, passed, reason in results:
        print(f"{'PASS' if passed else 'FAIL'} | {name} | {reason}")
    print(f"{'PASS' if cleanup[0] else 'FAIL'} | Cleanup | {cleanup[1]}")
    return 0 if all(passed for _, passed, _ in results) and cleanup[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
