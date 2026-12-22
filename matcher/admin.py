from django.contrib import admin

from .models import Analysis, ChatMessage


class ChatMessageInline(admin.TabularInline):
    """Shows an analysis's chat messages on its admin page."""

    model = ChatMessage
    extra = 0
    readonly_fields = ("role", "text", "created_at")


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    """Lets you browse saved analyses at /admin/ (needs a superuser account)."""

    list_display = ("created_at", "match_score", "summary")
    list_filter = ("created_at",)
    search_fields = ("summary", "job_description", "resume_text")
    readonly_fields = ("created_at", "owner")
    inlines = [ChatMessageInline]
