# 🤖 4-Agent Research & Report Pipeline (`multi-agent-research`)

A typed multi-agent research and executive report pipeline built with **PydanticAI** agent delegation (`RunContext` + shared `RunUsage`), **Streamlit**, **Rich CLI**, and **`pydantic-evals` + offline Logfire** telemetry benchmarks.

---

## 🏗️ Multi-Agent Architecture

```mermaid
flowchart TD
    UI[Streamlit Live Timeline UI & Rich CLI<br/>app.py • main.py] --> ORCH[Lead Research Orchestrator<br/>orchestrator_agent]
    ORCH -->|1. Decompose Topic| PLAN[Planner Agent<br/>ResearchPlan]
    ORCH -->|2. Investigate Sub-Questions| RES[Researcher Agents<br/>SubQuestionFinding]
    RES <-->|Staggered Web Search| DDGS[DuckDuckGo Search Tool<br/>ddgs]
    ORCH -->|3. Audit Gaps & Contradictions| FACT[Fact-Checker Agent<br/>FactCheckAudit]
    FACT -->|Optional Follow-Up Search| RES
    ORCH -->|4. Synthesize Cited Report| WRITE[Writer Agent<br/>FinalReport]
    WRITE --> MD[(Saved Markdown Reports<br/>reports/*.md)]
    ORCH -.->|OpenTelemetry Spans| EVAL[pydantic-evals Benchmark<br/>eval_pipeline.py]
```

---

## 📁 Project Structure

```text
multi-agent-research/
├── schemas.py          # Typed Pydantic contracts (ResearchPlan, SubQuestionFinding, FactCheckAudit, FinalReport)
├── agents.py           # 4 specialist agents + delegating orchestrator with shared RunContext usage tracking
├── app.py              # Streamlit web UI with live 4-stage handoff timeline & saved reports archive
├── main.py             # Interactive Rich terminal CLI runner
├── eval_pipeline.py    # pydantic-evals + offline Logfire delegation span, citation & LLMJudge benchmark
├── reports/            # Auto-generated cited Markdown research reports
├── pyproject.toml      # Project dependencies managed by uv
└── uv.lock             # Reproducible dependency lockfile
```

---

## 🚀 Quick Start

```bash
cd ~/ai-workspace/multi-agent-research
uv sync
uv run streamlit run app.py   # Launch interactive 4-agent web timeline
uv run main.py                # Or run in terminal CLI mode
uv run eval_pipeline.py       # Run automated pydantic-evals benchmark
```
