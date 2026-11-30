from fastapi import FastAPI
app = FastAPI(title="AI Interviewer")

@app.get("/health")
def health():
    return {"ok": True, "app": "AI Interviewer", "day": 1}
