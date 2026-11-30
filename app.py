from io import BytesIO
from uuid import uuid4

import streamlit as st

import interview
import questions
import scorecard
import store
from ingest import read_resume


@st.cache_resource
def ensure_jd_indexed() -> int:
    return store.index_jds()


st.set_page_config(page_title="AI Interviewer")
ensure_jd_indexed()
st.title("AI Interviewer")

for key, value in {
    "page": "Start",
    "questions": [],
    "question_index": 0,
    "session_id": None,
    "jd_text": "",
    "resume_text": "",
    "scorecard": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = value


if st.session_state.page == "Start":
    st.header("Start")
    jd_text = st.text_area("Paste the job description", height=220)
    resume_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

    if st.button("Start Interview", type="primary"):
        if not jd_text.strip():
            st.error("Paste a job description before starting.")
        elif resume_file is None:
            st.error("Upload a PDF resume before starting.")
        else:
            try:
                resume_text = read_resume(BytesIO(resume_file.getvalue()))
                if not resume_text.strip():
                    raise ValueError("No readable text was found in the uploaded PDF.")
                generated_questions = questions.generate_questions(
                    jd_text, resume_text, n=5
                )
                st.session_state.jd_text = jd_text
                st.session_state.resume_text = resume_text
                st.session_state.questions = generated_questions
                st.session_state.question_index = 0
                st.session_state.session_id = uuid4().hex
                st.session_state.scorecard = None
                st.session_state.page = "Interview"
                st.rerun()
            except Exception as error:
                st.error(f"Could not start the interview: {error}")

elif st.session_state.page == "Interview":
    st.header("Interview")
    index = st.session_state.question_index
    total = len(st.session_state.questions)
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
