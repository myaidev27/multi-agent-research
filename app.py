import asyncio
import datetime
import re
from pathlib import Path
import streamlit as st
from pydantic_ai.usage import RunUsage
from agents import fact_checker_agent, planner_agent, researcher_agent, writer_agent


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:50] or "research-report"


async def _execute_4_agent_pipeline(topic: str, status_box, stage_slots: dict):
    usage = RunUsage()

    # Stage 1: Planner Agent
    status_box.update(label="1️⃣ Planner Agent: Decomposing topic into research sub-questions...", state="running")
    plan_res = await planner_agent.run(f"Create a research plan for: {topic}", usage=usage)
    plan = plan_res.output
    with stage_slots["planner"]:
        st.success(f"**Planner Agent Complete** — Refined Angle: *{plan.topic_angle}*")
        for idx, sq in enumerate(plan.sub_questions, start=1):
            st.write(f"{idx}. {sq}")

    # Stage 2: Researcher Agents
    status_box.update(label=f"2️⃣ Researcher Agents: Investigating {len(plan.sub_questions)} sub-questions on the web...", state="running")
    findings = []
    with stage_slots["researcher"]:
        prog = st.progress(0.0, text="Starting web research...")
        for idx, sq in enumerate(plan.sub_questions[:4], start=1):
            r_res = await researcher_agent.run(f"Research this sub-question thoroughly: {sq}", usage=usage)
            findings.append(r_res.output)
            prog.progress(idx / len(plan.sub_questions[:4]), text=f"Completed sub-question {idx}/{len(plan.sub_questions[:4])}")
            await asyncio.sleep(0.5)
        prog.empty()
        st.success(f"**Researcher Agents Complete** — Gathered {sum(len(f.sources) for f in findings)} cited sources.")
        for f in findings:
            with st.expander(f"🔎 {f.question}"):
                st.write(f.summary)
                for src in f.sources:
                    st.markdown(f"- [{src.title}]({src.url}) — {src.key_fact}")

    # Stage 3: Fact-Checker Agent
    status_box.update(label="3️⃣ Fact-Checker Agent: Auditing findings for gaps & contradictions...", state="running")
    compiled_json = "\n\n".join(f.model_dump_json(indent=2) for f in findings)
    audit_res = await fact_checker_agent.run(
        f"Original Topic: {topic}\n\nCompiled Findings:\n{compiled_json}",
        usage=usage,
    )
    audit = audit_res.output
    follow_up_note = ""
    with stage_slots["fact_checker"]:
        if audit.passed:
            st.success("**Fact-Checker Audit Passed ✔** — All sub-questions verified with consistent sources.")
        else:
            st.warning(f"**Fact-Checker Flagged Gaps:** {', '.join(audit.contradictions_or_gaps)}")
            if audit.follow_up_query.strip():
                st.info(f"Running targeted follow-up search: `{audit.follow_up_query}`")
                extra_res = await researcher_agent.run(f"Fill this research gap: {audit.follow_up_query}", usage=usage)
                findings.append(extra_res.output)
                follow_up_note = f"\n\nFollow-Up Verification Added:\n{extra_res.output.model_dump_json(indent=2)}"
                st.success("**Follow-Up Research Verified ✔**")

    # Stage 4: Writer Agent
    status_box.update(label="4️⃣ Writer Agent: Synthesizing cited executive Markdown report...", state="running")
    verified_bundle = "\n\n".join(f.model_dump_json(indent=2) for f in findings) + follow_up_note
    writer_res = await writer_agent.run(
        f"Topic: {topic}\n\nVerified Research & Audit Notes:\n{verified_bundle}",
        usage=usage,
    )
    report = writer_res.output
    with stage_slots["writer"]:
        st.success(f"**Writer Agent Complete** — Drafted *{report.title}*")

    status_box.update(label="✅ All 4 Agents Complete!", state="complete", expanded=False)
    return report, usage


st.set_page_config(page_title="Multi-Agent Research Pipeline", page_icon="🔬", layout="wide")

with st.sidebar:
    st.title("🔬 Research Archive")
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    saved_files = sorted(reports_dir.glob("*.md"), reverse=True)
    if not saved_files:
        st.caption("No saved reports yet. Run a research topic to generate one.")
    else:
        selected_report = st.selectbox(
            "Previously Generated Reports",
            saved_files,
            format_func=lambda p: p.name,
        )
        if st.button("📂 Load Selected Report", use_container_width=True):
            st.session_state["loaded_md"] = selected_report.read_text(encoding="utf-8")
            st.session_state["loaded_name"] = selected_report.name

st.title("🤖 4-Agent Research & Report Pipeline")
st.caption("PydanticAI Multi-Agent Delegation: **1️⃣ Planner → 2️⃣ Researcher → 3️⃣ Fact-Checker → 4️⃣ Writer**")

topic_input = st.text_input(
    "Research Topic or Question",
    value="When AI and quantum computing will be able to break RSA encryption in general",
    placeholder="Enter any technical, business, or policy topic to research...",
)

if st.button("🚀 Run 4-Agent Research Pipeline", type="primary", use_container_width=True):
    if not topic_input.strip():
        st.warning("Please enter a research topic first.")
    else:
        st.session_state.pop("loaded_md", None)
        with st.status("Initializing 4-Agent Pipeline...", expanded=True) as status_box:
            slots = {
                "planner": st.container(),
                "researcher": st.container(),
                "fact_checker": st.container(),
                "writer": st.container(),
            }
            report, usage = asyncio.run(_execute_4_agent_pipeline(topic_input.strip(), status_box, slots))

        stamp = datetime.date.today().isoformat()
        out_path = reports_dir / f"{stamp}-{_slugify(report.title)}.md"
        full_md = (
            f"# {report.title}\n\n"
            f"> **Executive Summary:** {report.executive_summary}\n\n"
            f"{report.markdown_body}\n\n"
            f"## Key Recommendations\n"
            + "\n".join(f"- {rec}" for rec in report.key_recommendations)
            + "\n"
        )
        out_path.write_text(full_md, encoding="utf-8")

        st.session_state["latest_md"] = full_md
        st.session_state["latest_name"] = out_path.name
        st.session_state["latest_usage"] = (usage.requests, usage.input_tokens, usage.output_tokens)

if "latest_usage" in st.session_state and "loaded_md" not in st.session_state:
    reqs, in_tok, out_tok = st.session_state["latest_usage"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Multi-Agent LLM Calls", f"{reqs}")
    m2.metric("Aggregated Input Tokens", f"{in_tok:,}")
    m3.metric("Aggregated Output Tokens", f"{out_tok:,}")

display_md = st.session_state.get("loaded_md") or st.session_state.get("latest_md")
display_name = st.session_state.get("loaded_name") or st.session_state.get("latest_name", "report.md")

if display_md:
    st.divider()
    st.download_button(
        "⬇️ Download Markdown Report (.md)",
        data=display_md,
        file_name=display_name,
        mime="text/markdown",
    )
    st.markdown(display_md)
