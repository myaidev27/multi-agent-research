import logging
logging.getLogger("primp").setLevel(logging.ERROR)
logging.getLogger("ddgs").setLevel(logging.ERROR)
import asyncio
from dotenv import load_dotenv
from ddgs import DDGS
from pydantic_ai import Agent, ModelSettings, RunContext, UsageLimits
from pydantic_ai.models.fallback import FallbackModel
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider
from schemas import FactCheckAudit, FinalReport, ResearchPlan, SubQuestionFinding

load_dotenv()


def build_router(fast: bool = True) -> FallbackModel:
    ollama_local = OllamaModel(
        model_name="qwen3:8b",
        provider=OllamaProvider(base_url="http://localhost:11434/v1"),
        settings=ModelSettings(request_timeout=8.0),
    )
    if fast:
        return FallbackModel("google:gemini-3.5-flash-lite", "groq:openai/gpt-oss-120b", ollama_local)
    return FallbackModel("groq:openai/gpt-oss-120b", "google:gemini-3.5-flash-lite", ollama_local)


# 1. Planner Agent
planner_agent = Agent(
    model=build_router(fast=True),
    output_type=ResearchPlan,
    retries=2,
    instructions=(
        "You are a Lead Research Strategist. Break any user research topic into 3 or 4 sharp, "
        "non-overlapping sub-questions that cover facts, trade-offs, recent 2026 developments, and practical recommendations."
    ),
)

# 2. Researcher Agent (with live DuckDuckGo web search tool)
researcher_agent = Agent(
    model=build_router(fast=True),
    output_type=SubQuestionFinding,
    retries=3,
    instructions=(
        "You are an investigative web researcher. Call `search_web` AT MOST ONCE or TWICE per sub-question, then immediately synthesize your answer. "
        "sub-question accurately. Extract concrete facts, dates, and real URLs from the search results."
    ),
)


_search_calls = 0

@researcher_agent.tool_plain
def search_web(query: str, max_results: int = 4) -> str:
    global _search_calls
    _search_calls += 1
    if _search_calls > 2:
        return "Search limit reached for this sub-question. Synthesize your answer now from the results already gathered." 
    """Search the web via DuckDuckGo and return titles, URLs, and snippets."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "No search results returned."
        return "\n".join(
            f"- Title: {r.get('title', '')} | URL: {r.get('href', '')} | Snippet: {r.get('body', '')}"
            for r in results
        )
    except Exception as e:
        return f"Search error: {e}"


# 3. Fact-Checker Agent
fact_checker_agent = Agent(
    model=build_router(fast=True),
    output_type=FactCheckAudit,
    retries=2,
    instructions=(
        "You are a strict Editorial Fact-Checker. Audit the compiled research findings against the original prompt. "
        "Check for missing sub-questions, vague claims without sources, or conflicting numbers. "
        "Set `passed=True` if the research is solid; otherwise set `passed=False` and provide a targeted `follow_up_query`."
    ),
)

# 4. Writer Agent
writer_agent = Agent(
    model=build_router(fast=False),
    output_type=FinalReport,
    retries=2,
    instructions=(
        "You are an executive technical writer. Synthesize verified research findings into a clear, scannable Markdown report. "
        "Use short paragraphs, bullet points, comparison tables where helpful, and inline Markdown links `[Source Title](URL)`."
    ),
)

# 5. Top-Level Orchestrator Agent using PydanticAI Agent Delegation (ctx.usage)
orchestrator_agent = Agent(
    model=build_router(fast=True),
    output_type=FinalReport,
    retries=2,
    instructions=(
        "You are the Research Pipeline Director. Execute this exact 4-step multi-agent workflow:\n"
        "1) Call `delegate_planning` to break the topic into sub-questions.\n"
        "2) Call `delegate_parallel_research` with those sub-questions to gather web evidence.\n"
        "3) Call `delegate_fact_check` to audit the gathered findings (and run a follow-up search if needed).\n"
        "4) Call `delegate_writing` to produce the final polished report, then return that FinalReport."
    ),
)


@orchestrator_agent.tool
async def delegate_planning(ctx: RunContext[None], topic: str) -> str:
    """Delegate topic decomposition to the Planner Agent."""
    res = await planner_agent.run(f"Create a research plan for: {topic}", usage=ctx.usage)
    return res.output.model_dump_json(indent=2)


@orchestrator_agent.tool
async def delegate_parallel_research(ctx: RunContext[None], sub_questions: list[str]) -> str:
    """Delegate sub-questions to Researcher Agents with staggered pacing for free-tier APIs."""
    import json
    findings = []
    global _search_calls
    for q in sub_questions[:3]:
        _search_calls = 0
        res = await researcher_agent.run(f"Research this sub-question concisely (1 search, then answer): {q}", usage=ctx.usage)
        findings.append(res.output.model_dump())
        await asyncio.sleep(0.6)
    return json.dumps(findings, indent=2)


@orchestrator_agent.tool
async def delegate_fact_check(ctx: RunContext[None], topic: str, findings_json: str) -> str:
    """Delegate verification to the Fact-Checker Agent and run a follow-up search if a gap is found."""
    audit_res = await fact_checker_agent.run(
        f"Original Topic: {topic}\n\nCompiled Findings:\n{findings_json}",
        usage=ctx.usage,
    )
    audit = audit_res.output
    if not audit.passed and audit.follow_up_query.strip():
        extra_res = await researcher_agent.run(
            f"Fill this research gap concisely: {audit.follow_up_query}",
            usage=ctx.usage,
        )
        return (
            f"Audit Gaps Found: {audit.contradictions_or_gaps}\n"
            f"Follow-Up Finding Added:\n{extra_res.output.model_dump_json(indent=2)}"
        )
    return f"Fact-Check Passed: {audit.model_dump_json()}"


@orchestrator_agent.tool
async def delegate_writing(ctx: RunContext[None], topic: str, verified_findings: str) -> FinalReport:
    """Delegate final report synthesis to the Writer Agent."""
    res = await writer_agent.run(
        f"Topic: {topic}\n\nVerified Research & Audit Notes:\n{verified_findings}",
        usage=ctx.usage,
    )
    return res.output
