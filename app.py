"""Streamlit interface for the local research-writer-reviewer workflow."""

from __future__ import annotations

import os
import urllib.error
import urllib.request

import streamlit as st
from dotenv import load_dotenv

from crew import run_research_workflow

load_dotenv()


def check_ollama_connection(base_url: str, model: str) -> tuple[bool, str]:
    """Check that Ollama is reachable and the configured model is available."""
    tags_url = f"{base_url.rstrip('/')}/api/tags"
    try:
        with urllib.request.urlopen(tags_url, timeout=5) as response:
            import json

            payload = json.loads(response.read().decode("utf-8"))
        models = [item.get("name", "") for item in payload.get("models", [])]
        if not any(name == model or name.startswith(f"{model}:") for name in models):
            return False, f"The Ollama server is reachable, but model `{model}` is not installed. Run `ollama pull {model}` and try again."
        return True, "Ollama is ready."
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, (
            f"Could not connect to Ollama at `{base_url}` ({exc}). Start Ollama and verify "
            "`OLLAMA_BASE_URL` in your `.env` file."
        )
    except (ValueError, KeyError) as exc:
        return False, f"Ollama returned an unexpected response: {exc}"


st.set_page_config(page_title="CrewAI Research • Writer • Reviewer", page_icon="📝", layout="wide")
st.title("📝 CrewAI Research • Writer • Reviewer")
st.caption("A three-agent report workflow powered by a local Ollama model.")

with st.sidebar:
    st.subheader("Local model")
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1")
    st.text(f"Model: {ollama_model}")
    st.text(f"Ollama: {ollama_url}")
    st.caption("No paid cloud AI API is used. Ollama must be running on this machine.")

topic = st.text_input("Report topic", placeholder="e.g. The impact of urban green spaces on public health")

if st.button("Generate report", type="primary"):
    if not topic.strip():
        st.warning("Enter a topic before generating a report.")
    else:
        ready, message = check_ollama_connection(ollama_url, ollama_model)
        if not ready:
            st.error(message)
        else:
            with st.spinner("Researching, writing, and reviewing your report…"):
                try:
                    report = run_research_workflow(topic.strip())
                except Exception as exc:  # CrewAI can wrap provider/network errors in its own exceptions.
                    st.error(
                        "The workflow could not complete. Check that Ollama is running, the model is "
                        f"available, and your machine has enough memory. Details: {exc}"
                    )
                else:
                    st.success("Your reviewed report is ready.")
                    st.markdown(report)
                    safe_topic = "-".join(topic.strip().lower().split())[:60] or "report"
                    st.download_button(
                        "Download Markdown report",
                        data=report,
                        file_name=f"{safe_topic}-report.md",
                        mime="text/markdown",
                    )
