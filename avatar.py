import httpx

from config import BEY_API_KEY


BASE_URL = "https://api.bey.dev"
AVATAR_ID = "2ed7477f-3961-4ce1-b331-5e4530c55a57"


def _headers() -> dict[str, str]:
    # Keep the missing-key message close to the code that uses this service.
    if not BEY_API_KEY:
        raise RuntimeError(
            "BEY_API_KEY is missing. Get a free key from app.bey.dev, then add "
            "it to Streamlit secrets or your .env file."
        )
    return {"x-api-key": BEY_API_KEY}


def minutes_left() -> float:
    with httpx.Client(base_url=BASE_URL, headers=_headers(), timeout=30.0) as client:
        response = client.get("/v1/usage")
        response.raise_for_status()
    result = response.json()
    return result["remaining_seconds"] / 60


def create_interviewer(candidate_name: str, role: str, questions: list[str]) -> str:
    numbered_questions = "\n".join(
        f"{number}. {question}" for number, question in enumerate(questions, start=1)
    )
    system_prompt = (
        f"You are a professional interviewer for the {role} role. After the "
        "candidate introduces themselves, ask the numbered questions below "
        "one at a time, in order, and wait for the answer. Keep every message "
        "under two sentences. Ask each question as ONE short spoken sentence "
        "of under 20 words; if a numbered question is long, rephrase it in "
        "plain words and never read the long version aloud. Do not repeat the "
        "candidate's answer back. Ask one short follow-up only if an answer is "
        "vague. Give no feedback or explanations during the interview. You "
        "have only 90 seconds in total so move quickly. After the last "
        f"question, thank {candidate_name} by name and say the interview is "
        f"over.\n\n{numbered_questions}"
    )
    payload = {
        "name": "Interviewer",
        "avatar_id": AVATAR_ID,
        "language": "en",
        "greeting": (
            f"Hello {candidate_name}, welcome to the {role} interview. "
            "Please introduce yourself in a few sentences."
        ),
        "max_session_length_minutes": 2,
        "system_prompt": system_prompt,
    }

    with httpx.Client(base_url=BASE_URL, headers=_headers(), timeout=30.0) as client:
        response = client.post("/v1/agents", json=payload)
        response.raise_for_status()
    result = response.json()
    agent_id = result.get("id")
    if not agent_id and isinstance(result.get("data"), dict):
        agent_id = result["data"].get("id")
    if not isinstance(agent_id, str) or not agent_id:
        raise ValueError("Beyond Presence did not return an agent id.")
    return agent_id


def call_url(agent_id: str) -> str:
    return f"https://bey.chat/{agent_id}"


def latest_call(agent_id: str) -> dict | None:
    with httpx.Client(base_url=BASE_URL, headers=_headers(), timeout=30.0) as client:
        response = client.get("/v1/calls", params={"limit": 50})
        response.raise_for_status()
    result = response.json()
    calls = result.get("data", [])
    matches = [
        call
        for call in calls
        if isinstance(call, dict) and call.get("agent_id") == agent_id
    ]
    if not matches:
        return None
    # Call timestamps are ISO-formatted, so their order is chronological.
    return max(
        matches,
        key=lambda call: (
            call.get("status", {}).get("started_at")
            if isinstance(call.get("status"), dict)
            else ""
        )
        or "",
    )


def transcript(call_id: str) -> list[dict]:
    with httpx.Client(base_url=BASE_URL, headers=_headers(), timeout=30.0) as client:
        response = client.get(f"/v1/calls/{call_id}/messages")
        response.raise_for_status()
    result = response.json()
    messages = result.get("data") if isinstance(result, dict) else result
    if not isinstance(messages, list):
        raise ValueError("Beyond Presence returned an invalid transcript.")
    return messages


def pairs(messages: list[dict]) -> list[tuple[str, str]]:
    interview_pairs = []
    current_ai = None
    user_replies = []
    skipped_greeting = False

    for item in messages:
        sender = item.get("sender")
        message = item.get("message", "")
        if sender == "ai":
            if current_ai and user_replies:
                interview_pairs.append((current_ai, " ".join(user_replies)))
            if not skipped_greeting:
                skipped_greeting = True
                current_ai = None
            else:
                current_ai = message
            user_replies = []
        elif sender == "user" and current_ai and message:
            user_replies.append(message)

    return interview_pairs


def delete_interviewer(agent_id: str) -> None:
    with httpx.Client(base_url=BASE_URL, headers=_headers(), timeout=30.0) as client:
        response = client.delete(f"/v1/agents/{agent_id}")
        response.raise_for_status()


if __name__ == "__main__":
    interviewer_id = create_interviewer(
        "Bhargav",
        "AI Engineer",
        [
            "How would you design a retrieval-augmented generation pipeline?",
            "What is the difference between precision and recall?",
            "How do you evaluate an AI system for hallucinations?",
        ],
    )
    print(f"Agent ID: {interviewer_id}")
    print(f"Call URL: {call_url(interviewer_id)}")
    print(f"Latest call: {latest_call(interviewer_id)}")
