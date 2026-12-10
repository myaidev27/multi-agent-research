# AI Engineering Progress Log (`AI-Dev` Workspace)

**Hardware & Environment:** MacBook Air M5 (16GB RAM, 512GB SSD) • Isolated `AI-Dev` macOS Admin Account (`~/ai-workspace`) • Spotlight & iCloud Desktop/Docs Sync Excluded  
**Core Stack:** `uv` • Python 3.12 • PydanticAI • Pydantic Evals • Logfire (Offline) • Ollama (`qwen3:8b`, `nomic-embed-text`) • Groq Free Tier (`openai/gpt-oss-120b`) • Google AI Studio Free Tier (`gemini-3.5-flash-lite`) • LanceDB • Streamlit • Obsidian • VS Code • GitHub SSH

---

## Milestone 1: Isolated AI Development Environment
- Created a dedicated `AI-Dev` macOS account and Apple Account with Desktop/Documents iCloud sync disabled to keep virtual environments local.
- Isolated all repositories inside `~/ai-workspace` and excluded `~/ai-workspace`, `~/.ollama`, and `~/.cache` from Spotlight indexing.
- Installed Homebrew, `uv`, Python `3.12`, `ffmpeg`, and Visual Studio Code configured with `./.venv/bin/python`.
- Configured Git identity and generated an Ed25519 SSH key stored in macOS Keychain for `myaidev27`.

---

## Milestone 2: Multi-Provider CLI Agent (`myaidev27/first-agent`)
- **Multi-Provider Fallback Router:** Built a `FallbackModel` chain routing from local Ollama (`qwen3:8b` with a strict `5.0s` `request_timeout`) to Groq (`openai/gpt-oss-120b`) and Google AI Studio (`gemini-3.5-flash-lite`).
- **Custom Python Tools & Safety Gates:**
  - `search_web`: Resilient DuckDuckGo search (`ddgs`) with exception handling.
  - `read_workspace_file`: Path-restricted file reader scoped to `~/ai-workspace`.
  - `write_workspace_file` & `run_workspace_command`: Human-in-the-loop `[y/N]` terminal confirmation gates before modifying files or running shell commands.
- **Interactive Memory:** Built a multi-turn terminal chat loop (`message_history` sliced to the last 20 messages) with `/clear` support.

---

## Milestone 3: 35-Task PMBOK 8th Edition PMP Mastery Academy & Self-Verifying RAG Tutor (`myaidev27/pmp-course-agent` — Private Repo)
- **PMBOK 8th Edition & July 2026+ ECO Alignment (`syllabus.py`, `app.py`, `rag_tutor.py`):**
  - Updated all domain weights and mock exam distributions to the **July 2026+ PMP Examination Content Outline (`33% People / 41% Process / 26% Business Environment`)**.
  - Curated and indexed **2,139+ reference pages** across *PMBOK Guide 8th Edition* (6 Core Principles, 7 Performance Domains, 40 Processes & AI PMO tools), *2026 PMP ECO*, *2020 Scrum Guide*, *Process Groups Practice Guide*, 11 Packt PMBOK 8 training decks, Oliver Lehmann 2026 exam guides, and personal Obsidian Markdown notes into **LanceDB** with exact page-level citations.
  - Wired `search_reference_library` directly into module generation (`get_course_agent()`) with `max_tokens=16384` and a strict `QuizQuestion` Pydantic validator so lessons and quizzes pull directly from PMBOK 8th Edition PDFs first.
- **CS329A Self-Improving Agent Upgrades (`mock_exam.py`, `rag_tutor.py`, `podcast_maker.py`):**
  - **Execution-Grounded Math:** Wired deterministic `verify_evm_metrics` and `verify_pert_metrics` Python tools into the exam item writer so every generated calculation question has 100% verified numbers.
  - **Episodic Mistake Memory:** Connected SQLite `missed_questions` directly to `rag_tutor.py` (`get_episodic_mistakes` tool) and `podcast_maker.py` (`_load_module_mistakes`) so tutor drills and 2-host audio podcasts automatically target real blind spots.
  - **Sequential Verifier Loop (1-Retry Cap):** Added a fast citation & PMI-mindset verifier pass (`(verified ✔)`) with a 1-retry refinement cap and cached BM25 corpus indexing (`<5ms` hybrid retrieval).
  - **On-Demand Process-Level Critiques:** Added `🔍 Diagnose My Thought Process` buttons on missed mock-exam questions to identify the exact PMI decision step skipped and provide a custom decision rule.
- **Graphic Interpretation Labs, Financial Calculators & Simulators (`simulator.py`, `rag_tutor.py`):**
  - Built an interactive **Graphic Interpretation Lab** featuring Plotly **Quality Control Charts (Rule of 7)**, **5×5 Risk Heatmaps**, and **Stakeholder Power/Interest Grids** paired with exam questions.
  - Added deterministic Python calculators for **Business Case Financials (`NPV`, `ROI`, `Payback Period`)** alongside **EVM Lab**, **PERT & Critical Path Float Lab**, **Agile Sprint Burndown**, and **Ambiguous Business Environment / ESG / AI Decision Roleplays**.
- **Full 180-Question Marathon, Countdown Planner & Offline Visual Flowchart PDFs (`mock_exam.py`, `study_calendar.py`, `pdf_exporter.py`):**
  - Built a multi-batch simulator supporting **10Q, 30Q, and 60Q single sections** (scoped to quiz-completed modules) plus a **3-Section 180Q Dress-Rehearsal Marathon** with 10-minute breaks, `✂️ Strike Out` distractor elimination, and **76.7 sec/question** pacing metrics.
  - Built a 12-week Plotly study consistency heatmap, a **7-Day / 3-Day / 24-Hour Final-Week Exam Countdown Plan Generator**, a standalone macOS `.app` launcher (`launch_app.sh` + sidebar shutdown button), and an **offline Pillow flowchart renderer** in `pdf_exporter.py` with green skip-level branch arrows.
- **Automated Evaluation Suite (`eval_tutor.py`):** Built a `pydantic-evals` + offline `logfire` benchmark testing RAG citations, OpenTelemetry tool-call spans (`HasMatchingSpan`), `LLMJudge` servant-leadership rubrics, and deterministic math accuracy (`100.0% ✔`).

---

## Milestone 4: 4-Agent Research & Report Pipeline (`myaidev27/multi-agent-research`)
- **Typed Multi-Agent Delegation (`schemas.py`, `agents.py`):** Built a 4-stage research pipeline (**Planner -> Researcher -> Fact-Checker -> Writer**) coordinated by an orchestrator agent using PydanticAI `RunContext` delegation and shared `RunUsage` token/request accounting.
- **Fact-Checker Follow-Up Loop & Free-Tier Rate-Limit Guardrails:** Wired an editorial `FactCheckAudit` step that triggers targeted follow-up searches when gaps are detected, bounded by staggered pacing and a per-question `search_web` cap.
- **Dual Interfaces (`app.py`, `main.py`):** Built both a Streamlit web portal with a live 4-stage `st.status` handoff timeline + `.md` report archive and a Rich terminal CLI runner.
- **Automated Delegation & Citation Evals (`eval_pipeline.py`):** Built a `pydantic-evals` + offline `logfire` benchmark verifying OpenTelemetry delegation spans (`HasMatchingSpan`), inline Markdown `https://` citations, and `LLMJudge` executive synthesis rubrics.

---

## Key Engineering Takeaways
1. **Execution-Grounded Generation:** Giving exam-writer and tutor agents deterministic Python verification tools (`EVM`, `PERT`, `NPV/ROI/Payback`) eliminates arithmetic hallucinations at zero extra token cost.
2. **Episodic Memory Across Modalities:** Feeding SQLite mistake logs into both the RAG chat tutor and audio podcast generator turns passive review into targeted blind-spot remediation.
3. **Bounded Verification & Schema Guards:** Capping verifier retries at 1 and enforcing Pydantic `@field_validator` checks prevents latency spikes and malformed JSON leaks.
4. **Hybrid Retrieval & Offline Fallbacks:** Combining cached BM25 + LanceDB vector search via Reciprocal Rank Fusion and pairing cloud APIs with local macOS tools (`say`, `ffmpeg`, `Pillow`, `Ollama`) ensures speed and offline reliability.

---

## Next Milestones
- [ ] Complete Phase 1–4 PMP modules and maintain daily study streaks toward the Target Exam Date.
- [ ] Start **Project 4** in `~/ai-workspace`: a **Stateful `pydantic-graph` Human-in-the-Loop Approval Workflow** or an **MCP (Model Context Protocol) Server & Client Integration**.
