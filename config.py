import os
import sys
from pathlib import Path

from dotenv import load_dotenv


def _get_setting(name: str) -> str | None:
    if "streamlit" in sys.modules:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        if get_script_run_ctx(suppress_warning=True) is not None:
            import streamlit as st

            return st.secrets.get(name)

    load_dotenv(Path(__file__).resolve().with_name(".env"))
    return os.getenv(name)


GROQ_API_KEY = _get_setting("GROQ_API_KEY")
BEY_API_KEY = _get_setting("BEY_API_KEY")
GEMINI_API_KEY = _get_setting("GEMINI_API_KEY")
DATABASE_URL = _get_setting("DATABASE_URL")

if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is missing. Set it in Streamlit secrets or copy "
        ".env.example to .env and paste your free key from console.groq.com."
    )
