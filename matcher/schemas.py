"""The shape of a match result. Gemini must reply in exactly this shape."""
from pydantic import BaseModel, Field


class MatchResult(BaseModel):
    match_score: int = Field(ge=0, le=100, description="How well the resume fits the job, 0-100.")
    matching_skills: list[str] = Field(description="Skills in the job description that the resume shows.")
    missing_skills: list[str] = Field(description="Skills the job asks for that the resume does not show.")
    rewritten_bullets: list[str] = Field(
        min_length=3,
        max_length=5,
        description="3-5 resume bullet points, rewritten to fit the job, using only facts from the resume.",
    )
    summary: str = Field(description="One sentence summarizing the fit.")
