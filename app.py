from io import BytesIO
from uuid import uuid4

import streamlit as st
import streamlit.components.v1 as components

import avatar
import ingest
import interview
import questions
import scorecard
import store


@st.cache_resource
def ensure_jd_indexed() -> int:
    return store.index_jds()


st.set_page_config(page_title="AI Interviewer")
ensure_jd_indexed()
st.title("AI Interviewer")

for key, value in {
    "page": "Start",
    "messages": [{"role": "assistant", "content": "Hi! Say your name."}],
    "name": "",
    "role": "",
    "questions": [],
    "question_index": 0,
    "session_id": None,
    "jd_text": "",
    "resume_text": "",
    "agent_id": None,
    "call_messages": [],
    "scorecard": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = value


if st.session_state.page == "Start":
    st.header("Start")
    mode = st.radio(
        "Interview mode",
        ["Video (avatar)", "Text"],
        horizontal=True,
        key="interview_mode",
    )
    create_avatar = mode == "Video (avatar)"
    if create_avatar:
        try:
            minutes = avatar.minutes_left()
            st.caption(f"Free interview minutes left this month: {minutes:.1f}")
            if minutes < 2:
                st.warning(
                    "Not enough free minutes for a video interview this month; "
                    "switch to Text mode or wait for the reset."
                )
                create_avatar = False
        except Exception:
            pass

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    if not st.session_state.name:
        prompt = "Say your name."
    elif not st.session_state.role:
        prompt = "What role are you applying for?"
    else:
        prompt = None

    if prompt:
        reply = st.chat_input(prompt)
        if reply:
            reply = reply.strip()
            if reply:
                st.session_state.messages.append({"role": "user", "content": reply})
                if not st.session_state.name:
                    st.session_state.name = reply
                    response = f"Nice to meet you, {reply}. What role are you applying for?"
                else:
                    st.session_state.role = reply
                    response = "Great. Upload your resume (PDF) below."
                st.session_state.messages.append(
                    {"role": "assistant", "content": response}
                )
                st.rerun()

    if st.session_state.name and st.session_state.role:
        resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
        if resume_file is not None:
            try:
                resume_text = ingest.read_resume(BytesIO(resume_file.getvalue()))
                if not resume_text.strip():
                    raise ValueError("No readable text was found in the uploaded PDF.")

                relevant_chunks = store.search(st.session_state.role, k=4)
                jd_text = "\n\n".join(
                    f"Source: {source}\n{chunk}" for source, chunk in relevant_chunks
                )
                if not jd_text.strip():
                    raise ValueError("No job description chunks were found for that role.")

                generated_questions = questions.generate_questions(
                    jd_text, resume_text, n=3
                )
                agent_id = None
                if create_avatar:
                    agent_id = avatar.create_interviewer(
                        st.session_state.name,
                        st.session_state.role,
                        [item["question"] for item in generated_questions],
                    )

                st.session_state.jd_text = jd_text
                st.session_state.resume_text = resume_text
                st.session_state.questions = generated_questions
                st.session_state.question_index = 0
                st.session_state.session_id = uuid4().hex
                st.session_state.agent_id = agent_id
                st.session_state.call_messages = []
                st.session_state.scorecard = None
                st.session_state.page = "Interview"
                st.rerun()
            except Exception as error:
                st.error(f"Could not start the interview: {error}")

elif st.session_state.page == "Interview":
    if st.session_state.agent_id:
        st.header(f"Interview for {st.session_state.role}: {st.session_state.name}")
        st.write(
            "Allow camera and microphone access, then click **Start Conversation**. "
            "The interview lasts about 90 seconds."
        )
        components.iframe(avatar.call_url(st.session_state.agent_id), height=620)

        if st.button("I finished the interview"):
            try:
                call = avatar.latest_call(st.session_state.agent_id)
                status = call.get("status") if isinstance(call, dict) else None
                call_id = call.get("id") if isinstance(call, dict) else None
                if (
                    not call
                    or not isinstance(status, dict)
                    or status.get("type") != "completed"
                ):
                    st.warning(
                        "The call has not ended yet, wait a few seconds and click again"
                    )
                else:
                    if not isinstance(call_id, str):
                        raise ValueError("The completed call did not include a call id.")
                    messages = avatar.transcript(call_id)
                    for question, answer in avatar.pairs(messages):
                        interview.evaluate_and_save(
                            st.session_state.session_id, question, answer
                        )
                    st.session_state.call_messages = messages
                    st.session_state.page = "Scorecard"
                    st.rerun()
            except Exception as error:
                st.error(f"Could not finish the interview: {error}")
    else:
        index = st.session_state.question_index
        total = len(st.session_state.questions)
        st.header("Interview")
        st.progress((index + 1) / total)
        st.write(f"Question {index + 1} of {total}")
        question = st.session_state.questions[index]["question"]
        st.subheader(question)

        with st.form(key=f"answer_form_{index}"):
            answer = st.text_area("Your answer", height=180)
            submitted = st.form_submit_button("Submit")

        if submitted:
            try:
                interview.evaluate_and_save(
                    st.session_state.session_id, question, answer
                )
                if index + 1 == total:
                    st.session_state.page = "Scorecard"
                else:
                    st.session_state.question_index = index + 1
                st.rerun()
            except Exception as error:
                st.error(f"Could not submit your answer: {error}")

elif st.session_state.page == "Scorecard":
    st.header("Final Scorecard")
    if st.session_state.scorecard is None:
        try:
            st.session_state.scorecard = scorecard.build_scorecard(
                st.session_state.session_id,
                st.session_state.jd_text,
                st.session_state.resume_text,
            )
        except Exception as error:
            st.error(f"Could not build the scorecard: {error}")
            st.stop()

    result = st.session_state.scorecard
    interview_metric, match_metric = st.columns(2)
    interview_metric.metric("Interview score", f"{result['interview_score']}/100")
    match_metric.metric("Resume-job match", f"{result['match_percent']}%")

    st.subheader("Missing skills")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")

    st.subheader("Resume project suggestion")
    st.info(result["project_line"])

    st.subheader("Question-by-question results")
    st.dataframe(result["per_question"], use_container_width=True, hide_index=True)

    if st.session_state.call_messages:
        with st.expander("Transcript"):
            for message in st.session_state.call_messages:
                sender = message.get("sender", "unknown")
                text = message.get("message", "")
                st.write(f"**{sender}:** {text}")
