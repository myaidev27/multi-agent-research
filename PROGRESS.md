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

## Milestone 3: 35-Task PMP Mastery Academy & Self-Verifying RAG Tutor (`myaidev27/pmp-course-agent` — Private Repo)
- **Guided 4-Phase Beginner Curriculum (`syllabus.py`):** Sequenced all **35 official PMI ECO tasks** by learning dependencies (*Phase 1: Foundations & Value* -> *Phase 2: People & Servant Leadership* -> *Phase 3: Execution, Math & Control* -> *Phase 4: Closure & Org Change*) aligned with the 2026/2027 PMP exam blueprint, Target Exam Date pacing (`modules/week`), and one-click *"Go to Next Module"* navigation.
- **CS329A Self-Improving Agent Upgrades (`mock_exam.py`, `rag_tutor.py`, `podcast_maker.py`):**
  - **Execution-Grounded Math:** Wired deterministic `verify_evm_metrics` and `verify_pert_metrics` Python tools into the exam item writer so every generated calculation question has 100% verified numbers.
  - **Episodic Mistake Memory:** Connected SQLite `missed_questions` directly to `rag_tutor.py` (`get_episodic_mistakes` tool) and `podcast_maker.py` (`_load_module_mistakes`) so tutor drills and 2-host audio podcasts automatically target real blind spots.
  - **Sequential Verifier Loop (1-Retry Cap):** Added a fast citation & PMI-mindset verifier pass (`(verified ✔)`) with a 1-retry refinement cap and cached BM25 corpus indexing (`<5ms` hybrid retrieval).
  - **On-Demand Process-Level Critiques:** Added `🔍 Diagnose My Thought Process` buttons on missed mock-exam questions to identify the exact PMI decision step skipped and provide a custom decision rule.
- **Full 180-Question Marathon & Exam Section Simulator (`mock_exam.py`):** Built a multi-batch simulator supporting **10Q, 30Q, and 60Q single sections** (scoped to quiz-completed modules) plus a **3-Section 180Q Dress-Rehearsal Marathon** with 10-minute breaks, `✂️ Strike Out` distractor elimination, and **76.7 sec/question** pacing metrics.
- **NotebookLM-Style 2-Host Audio Podcast & 5-Slide Video Lectures (`podcast_maker.py`, `video_maker.py`):** Built conversational Coach + Student `.mp3` podcasts and 5-slide beginner teaching videos (`Pillow` + `edge-tts` + offline macOS `say` speech fallback + `ffmpeg`), plus YouTube discovery and clickable `⏩ MM:SS` timestamp jump buttons.
- **Interactive Simulators, Obsidian Notes & Study Calendar (`simulator.py`, `study_calendar.py`, `app.py`):** Built module-matched **EVM**, **PERT**, **Burndown**, and **Decision Roleplay** labs, split-pane Markdown notes (`reference_docs/<id>-my-notes.md`), a 12-week Plotly study consistency heatmap, and a standalone single-instance macOS `.app` launcher (`launch_app.sh` + sidebar shutdown button).
- **Automated Evaluation Suite (`eval_tutor.py`):** Built a `pydantic-evals` + offline `logfire` benchmark testing RAG citations, OpenTelemetry tool-call spans (`HasMatchingSpan`), `LLMJudge` rubrics, and deterministic math accuracy (`100.0% ✔`).

---

## Key Engineering Takeaways
1. **Execution-Grounded Generation:** Giving exam-writer agents deterministic Python verification tools eliminates arithmetic hallucinations at zero extra token cost.
2. **Episodic Memory Across Modalities:** Feeding SQLite mistake logs into both the RAG chat tutor and audio podcast generator turns passive review into targeted blind-spot remediation.
3. **Bounded Verification Loops:** Capping verifier retries at 1 and fast-pathing already-cited answers prevents latency spikes while safeguarding accuracy.
4. **Hybrid Retrieval & Offline Fallbacks:** Combining cached BM25 + LanceDB vector search via Reciprocal Rank Fusion and pairing cloud TTS/LLMs with local macOS tools (`say`, `ffmpeg`, Ollama) ensures speed and offline reliability.

---

## Next Milestones
- [ ] Complete Phase 1–4 modules and maintain daily study streaks toward the Target Exam Date.
- [ ] Start **Project 3** in `~/ai-workspace`: a **Multi-Agent Research & Report Pipeline** (`Planner -> Researcher -> Fact-Checker -> Writer`) using PydanticAI agent delegation.

---

## Milestone 4: 4-Agent Research & Report Pipeline (`myaidev27/multi-agent-research`)
- **Typed Multi-Agent Delegation (`schemas.py`, `agents.py`):** Built a 4-stage research pipeline (**Planner -> Researcher -> Fact-Checker -> Writer**) coordinated by an orchestrator agent using PydanticAI `RunContext` delegation and shared `RunUsage` token/request accounting.
- **Fact-Checker Follow-Up Loop & Free-Tier Rate-Limit Guardrails:** Wired an editorial `FactCheckAudit` step that triggers targeted follow-up searches when gaps are detected, bounded by staggered pacing and a per-question `search_web` cap.
- **Dual Interfaces (`app.py`, `main.py`):** Built both a Streamlit web portal with a live 4-stage `st.status` handoff timeline + `.md` report archive and a Rich terminal CLI runner.
- **Automated Delegation & Citation Evals (`eval_pipeline.py`):** Built a `pydantic-evals` + offline `logfire` benchmark verifying OpenTelemetry delegation spans (`HasMatchingSpan`), inline Markdown `https://` citations, and `LLMJudge` executive synthesis rubrics.
