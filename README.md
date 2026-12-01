# Incident Response Agent

An AI agent that investigates failing services from their logs and metrics,
finds the root cause, and reports it with evidence. Built with LangGraph.

> An assistant that cuts incident investigation time, not a replacement for engineers.

## What it does

Given an alert (e.g. "errors on /data"), the agent:
1. Reads the service's logs and metrics using tools
2. Reasons about what is wrong, calling tools as needed (ReAct loop)
3. Reports a root cause with the supporting evidence

It is read-only by design: the agent investigates and recommends, but takes
no action on the system.

## Architecture

Built as a LangGraph state graph with tool-calling:

- **call_model** — the LLM decides which tool to call or writes the final answer
- **tools** — `read_logs` and `get_metrics` (read-only investigation tools)
- **critic** — reviews the draft answer: does the evidence support the cause?
- **revise** — the agent revises if the critic rejects the answer

```
START → call_model → tools → call_model → critic → (approve) → END
                                               → (revise) → revise → critic
```

Three agent versions are included for comparison:
- `agent.py` (v1) — base ReAct agent
- `agent_v2.py` — adds a planning step before investigation
- `agent_v3.py` — adds a reflection critic (recommended)

## Components

| File | Purpose |
|------|---------|
| `app.py` | Test service that simulates faults (crash, slow, cascade, injection, etc.) |
| `tools.py` | `read_logs`, `get_metrics` |
| `agent.py` / `agent_v2.py` / `agent_v3.py` | Agent versions |
| `test_cases.py` | 21 evaluation cases across distinct failure modes |
| `compare.py` | Evaluation harness, runs all cases and saves results |
| `EVAL_REPORT.md` | Findings from the evaluation |

## Evaluation

The agent is tested on 21 synthetic incidents covering database crashes,
latency, intermittent errors, cascading failures, misleading alerts,
prompt injection, noisy logs, unknown errors, missing logs, and downstream
dependency failures.

**Key finding:** keyword-based grading scored all agents ~100%, but a manual
audit revealed the base agent hallucinated confident causes for unknown
errors (e.g. "quantum flux desync") and misreported missing-log incidents
as healthy. Adding a reflection critic fixed both: the agent now admits
uncertainty on ambiguous cases while staying accurate on clear ones.

Full details in [EVAL_REPORT.md](EVAL_REPORT.md).

## Guardrails

- **Read-only tools** — the agent cannot modify the system
- **Prompt-injection resistance** — log content is treated as untrusted data;
  the agent does not obey instructions found in logs
- **Bounded loops** — the reflection loop is capped to prevent infinite retries
- **Crash-safe evaluation** — results are saved incrementally

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
```

Create a `.env` file with your API key:
```
GEMINI_API_KEY=your-key-here
```

## Running

Start the test service:
```bash
uvicorn app:app --reload
```

In another terminal, run an agent:
```bash
python agent_v3.py
```

Or run the full evaluation:
```bash
python compare.py
```

## Tech stack

Python, LangGraph, LangChain, Gemini, FastAPI

## Roadmap

- [x] ReAct investigation agent
- [x] Evaluation harness with failure-mode coverage
- [x] Planning variant
- [x] Reflection critic
- [ ] LLM-as-judge grading (replace keyword matching)
- [ ] Retrieval of past incidents / runbooks (RAG)
- [ ] Human approval gate for actions
- [ ] Multi-agent (supervisor + specialists)
- [ ] Deployment (webhook trigger, Docker)