import json
from pathlib import Path

from groq import Groq

import store
from config import GROQ_API_KEY
from ingest import DATA_DIR, read_resume


def generate_questions(jd_text: str, resume_text: str, n: int = 8) -> list[dict[str, str]]:
    # Find the job details that best match the pasted description.
    relevant_chunks = store.search(jd_text[:1000], k=4)
    retrieved_text = "\n\n".join(
        f"Source: {source}\n{chunk}" for source, chunk in relevant_chunks
    )

    prompt = f"""Create exactly {n} interview questions for THIS job and THIS candidate.
Mix technical questions with questions about the candidate's projects. Every question
must be tied to a skill explicitly named in the job description. Return only a JSON
array of objects with exactly these string fields: "question" and "skill".

JOB DESCRIPTION:
{jd_text}

RETRIEVED JOB DESCRIPTION CHUNKS:
{retrieved_text}

CANDIDATE RESUME:
{resume_text}
"""

    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
    )
    content = response.choices[0].message.content
    if not content:
        raise ValueError("The model returned an empty response.")

    # Remove markdown fences if the model adds them around the JSON.
    content = content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        if content.rstrip().endswith("```"):
            content = content.rstrip()[:-3].strip()

    questions = json.loads(content)
    if (
        not isinstance(questions, list)
        or len(questions) != n
        or any(
            not isinstance(item, dict)
            or set(item) != {"question", "skill"}
            or not isinstance(item["question"], str)
            or not isinstance(item["skill"], str)
            for item in questions
        )
    ):
        raise ValueError(f"The model response must contain exactly {n} question/skill objects.")
    return questions


if __name__ == "__main__":
    jd_path = DATA_DIR / "jds" / "evnek_junior_generative_ai_engineer.txt"
    resume_path = DATA_DIR / "sample_resume.pdf"
    questions = generate_questions(
        jd_path.read_text(encoding="utf-8"),
        read_resume(resume_path),
    )
    for number, item in enumerate(questions, start=1):
        print(f"{number}. {item['question']} [{item['skill']}]")
