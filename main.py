import asyncio
import datetime
import re
from pathlib import Path
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from agents import orchestrator_agent

console = Console()


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:50] or "research-report"


async def run_pipeline(topic: str) -> None:
    console.print(Panel(f"[bold cyan]Multi-Agent Research Pipeline[/bold cyan]\nTopic: [white]{topic}[/white]"))
    try:
        with console.status("[bold green]Delegating: Planner -> Researchers -> Fact-Checker -> Writer..."):
            result = await orchestrator_agent.run(f"Produce a comprehensive, cited research report on: {topic}")
    except BaseException as exc:
        console.print(f"[bold red]Pipeline Error:[/bold red] {exc!r}")
        for sub in getattr(exc, "exceptions", []):
            console.print(f"  [yellow]-> Sub-exception:[/yellow] {sub!r}")
        return

    report = result.output
    usage = result.usage()

    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    stamp = datetime.date.today().isoformat()
    out_file = reports_dir / f"{stamp}-{_slugify(report.title)}.md"

    full_md = (
        f"# {report.title}\n\n"
        f"> **Executive Summary:** {report.executive_summary}\n\n"
        f"{report.markdown_body}\n\n"
        f"## Key Recommendations\n"
        + "\n".join(f"- {rec}" for rec in report.key_recommendations)
        + "\n"
    )
    out_file.write_text(full_md, encoding="utf-8")

    console.print(Markdown(full_md))
    console.print(
        Panel(
            f"[bold green]Saved Report:[/bold green] `{out_file}`\n"
            f"[bold cyan]Aggregated Multi-Agent Usage:[/bold cyan] "
            f"{usage.requests} LLM requests • {usage.input_tokens:,} input tokens • {usage.output_tokens:,} output tokens",
            title="Pipeline Complete",
        )
    )


def main() -> None:
    console.print("[bold]Enter a research topic[/bold] (or press Enter for default demo topic):")
    user_topic = input("> ").strip()
    if not user_topic:
        user_topic = "How AI agents and hybrid RAG architectures are transforming enterprise project management in 2026"
    asyncio.run(run_pipeline(user_topic))


if __name__ == "__main__":
    main()
