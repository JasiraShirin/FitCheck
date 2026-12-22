from django.db import models
from django.utils import timezone

from .schemas import MatchResult


class Analysis(models.Model):
    """One saved resume-vs-job analysis."""

    created_at = models.DateTimeField(auto_now_add=True)

    # Random ID of the browser that created it, so each browser only sees its own history.
    owner = models.CharField(max_length=32, db_index=True, default="")

    # What the user gave us
    resume_text = models.TextField()
    job_description = models.TextField()

    # What Gemini returned (already validated by the MatchResult schema)
    match_score = models.PositiveSmallIntegerField()
    matching_skills = models.JSONField(default=list)
    missing_skills = models.JSONField(default=list)
    rewritten_bullets = models.JSONField(default=list)
    summary = models.TextField()

    class Meta:
        ordering = ["-created_at"]  # newest first
        verbose_name_plural = "analyses"

    def __str__(self):
        return f"{self.created_at:%Y-%m-%d %H:%M} · score {self.match_score}"

    @classmethod
    def create_from_result(cls, owner: str, resume_text: str, job_description: str, result: MatchResult) -> "Analysis":
        """Save a validated Gemini result together with the inputs."""
        return cls.objects.create(
            owner=owner,
            resume_text=resume_text,
            job_description=job_description,
            **result.model_dump(),
        )

    def to_result(self) -> MatchResult:
        """Turn the saved row back into the MatchResult the templates use."""
        return MatchResult(
            match_score=self.match_score,
            matching_skills=self.matching_skills,
            missing_skills=self.missing_skills,
            rewritten_bullets=self.rewritten_bullets,
            summary=self.summary,
        )


class ChatMessage(models.Model):
    """One message in the follow-up chat of an analysis."""

    ROLE_CHOICES = [("user", "User"), ("model", "FitCheck")]

    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=5, choices=ROLE_CHOICES)
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at", "id"]  # oldest first, like a chat

    def __str__(self):
        return f"{self.get_role_display()}: {self.text[:50]}"
