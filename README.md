# CrewAI Research • Writer • Reviewer

A modular, three-agent report-generation app built with Python, CrewAI, and Streamlit. The Researcher gathers and organizes information, the Writer turns it into a structured report, and the Reviewer checks and improves the draft. The final reviewed report is shown as Markdown and can be downloaded as a `.md` file.

All model inference uses a **locally running Ollama model**; the project does not call paid cloud AI APIs. Generated research may not be current or independently verified, so review important claims and sources before relying on them.

## Prerequisites

- Python 3.10 or newer
- [Ollama](https://ollama.com/) installed and running
- Sufficient local memory for your selected model

Download the default model:

```bash
ollama pull llama3.1
```

If Ollama is not already running as a service, start it in a separate terminal with `ollama serve`.

## Setup

From the project directory, create and activate a virtual environment:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
```

Install dependencies and configure local settings:

```bash
pip install -r requirements.txt
cp .env.example .env
```

On Windows, copy `.env.example` to `.env` manually if `cp` is unavailable. Edit `.env` only if you need to change the Ollama URL or model. The defaults are `http://localhost:11434` and `llama3.1`.

## Run

Start the Streamlit frontend:

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit, enter a topic, and choose **Generate report**. The app checks Ollama connectivity and verifies that the configured model is installed before starting. On success, the reviewed Markdown report appears on the page and can be downloaded.

## Configuration

- `OLLAMA_BASE_URL`: Ollama server URL, default `http://localhost:11434`.
- `OLLAMA_MODEL`: locally installed Ollama model name, default `llama3.1`.

The Researcher, Writer, and Reviewer prompts live in `config/agents.yaml`; task instructions and expected outputs live in `config/tasks.yaml`. `crew.py` assembles these into a `Process.sequential` Crew. The Writer receives the research task output as context, and the Reviewer receives both the research and writing outputs.

## Project files

- `app.py` — Streamlit UI, Ollama readiness checks, error handling, and Markdown download.
- `crew.py` — Crew construction and workflow execution.
- `agents.py` / `tasks.py` — modular agent and task factories.
- `config/agents.yaml` / `config/tasks.yaml` — prompt and task configuration.
