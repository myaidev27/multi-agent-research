from pydantic_ai import UsageLimits
import re
from dataclasses import dataclass
import logfire
from pydantic_ai.models.fallback import FallbackModel
from pydantic_evals import Case, Dataset
from pydantic_evals.evaluators import Evaluator, EvaluatorContext, HasMatchingSpan, LLMJudge
from agents import orchestrator_agent

# Capture OpenTelemetry delegation spans locally in memory (no Logfire cloud token required)
logfire.configure(send_to_logfire=False, console=False)
logfire.instrument_pydantic_ai()


@dataclass
class HasMarkdownCitations(Evaluator[str, str]):
    """Verify that the final report includes at least `min_links` inline [Title](https://...) citations."""

    min_links: int = 2

    def evaluate(self, ctx: EvaluatorContext[str, str]) -> bool:
        links = re.findall(r"\[[^\]]+\]\(https?://[^\)]+\)", ctx.output or "")
        return len(links) >= self.min_links


async def run_research_task(topic: str) -> str:
    res = await orchestrator_agent.run(f"Produce a comprehensive, cited research report on: {topic}", usage_limits=UsageLimits(request_limit=80))
    rep = res.output
    recs = "\n".join(f"- {r}" for r in rep.key_recommendations)
    return (
        f"# {rep.title}\n\n"
        f"Executive Summary: {rep.executive_summary}\n\n"
        f"{rep.markdown_body}\n\n"
        f"## Key Recommendations\n{recs}"
    )


judge_router = FallbackModel("google:gemini-3.5-flash-lite", "groq:openai/gpt-oss-120b")

dataset = Dataset(
    name="multi_agent_research_benchmark",
    cases=[
        Case(
            name="post_quantum_rsa_timeline",
            inputs="Post-quantum cryptography migration timeline and when quantum computers could threaten RSA-2048",
            evaluators=[
                HasMatchingSpan(
                    query={"name_contains": "delegate_planning"},
                    evaluation_name="delegated_to_planner",
                ),
                HasMatchingSpan(
                    query={"name_contains": "delegate_parallel_research"},
                    evaluation_name="delegated_to_researcher",
                ),
                HasMatchingSpan(
                    query={"name_contains": "delegate_fact_check"},
                    evaluation_name="delegated_to_fact_checker",
                ),
                HasMatchingSpan(
                    query={"name_contains": "delegate_writing"},
                    evaluation_name="delegated_to_writer",
                ),
                HasMarkdownCitations(min_links=2),
                LLMJudge(
                    rubric=(
                        "The report directly answers the prompt with an executive summary, structured sections, "
                        "concrete technical details (e.g., Shor's algorithm, NIST PQC standards), inline Markdown links, "
                        "and actionable recommendations."
                    ),
                    model=judge_router,
                    include_input=True,
                ),
            ],
        ),
        Case(
            name="hybrid_rag_enterprise_pm",
            inputs="Benefits of combining BM25 keyword search with dense vector search (Hybrid RAG) for enterprise knowledge bases",
            evaluators=[
                HasMatchingSpan(
                    query={"name_contains": "delegate_parallel_research"},
                    evaluation_name="delegated_to_researcher",
                ),
                HasMatchingSpan(
                    query={"name_contains": "delegate_fact_check"},
                    evaluation_name="delegated_to_fact_checker",
                ),
                HasMarkdownCitations(min_links=2),
                LLMJudge(
                    rubric=(
                        "The report clearly explains why combining BM25 lexical matching with semantic vector embeddings "
                        "improves exact-term recall and includes real cited sources and actionable recommendations."
                    ),
                    model=judge_router,
                    include_input=True,
                ),
            ],
        ),
    ]
)


if __name__ == "__main__":
    print("Running pydantic-evals 4-agent delegation & citation benchmark (max_concurrency=1)...")
    report = dataset.evaluate_sync(run_research_task, max_concurrency=1)
    report.print(include_input=True, include_output=False)
