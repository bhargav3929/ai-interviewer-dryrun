from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="AI Interviewer")


class QuestionsRequest(BaseModel):
    jd: str
    resume: str


@app.get("/health")
def health():
    return {"ok": True, "app": "AI Interviewer", "day": 1}


@app.post("/questions")
def questions(request: QuestionsRequest):
    jd_excerpt = request.jd[:60]
    return {
        "questions": [
            f"What experience do you have related to {jd_excerpt}?",
            f"How would you approach a challenge involving {jd_excerpt}?",
            f"What strengths would you bring to work on {jd_excerpt}?",
        ]
    }
