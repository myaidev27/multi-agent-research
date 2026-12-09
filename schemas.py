from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    topic_angle: str = Field(description="Refined scope and objective of the research")
    sub_questions: list[str] = Field(description="3 to 4 distinct, non-overlapping research questions to investigate")


class SourceItem(BaseModel):
    title: str
    url: str
    key_fact: str = Field(description="Specific fact, statistic, or finding extracted from this source")


class SubQuestionFinding(BaseModel):
    question: str
    summary: str = Field(description="Concise 3-4 sentence synthesis answering this sub-question")
    sources: list[SourceItem] = Field(description="2 to 4 verified sources supporting the summary")


class FactCheckAudit(BaseModel):
    passed: bool = Field(description="True if findings are consistent, well-sourced, and cover all sub-questions")
    contradictions_or_gaps: list[str] = Field(description="Any unsupported claims, conflicting numbers, or missing angles")
    follow_up_query: str = Field(default="", description="If passed is False, a single targeted search query to fill the gap")


class FinalReport(BaseModel):
    title: str
    executive_summary: str = Field(description="High-level 3-4 sentence takeaway for a decision-maker")
    markdown_body: str = Field(description="Full structured report in Markdown with headings, bullet points, and inline [Title](URL) citations")
    key_recommendations: list[str] = Field(description="3 to 5 actionable takeaways or next steps")
