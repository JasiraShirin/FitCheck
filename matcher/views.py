import uuid
from urllib.parse import urlparse

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import MatchForm
from .models import Analysis, ChatMessage
from .services import MatcherError, analyze, chat_reply

MAX_CHAT_CHARS = 1000  # longest chat message a user can send


def score_level(score: int) -> str:
    """CSS class for the score color: green, amber or red."""
    if score >= 70:
        return "high"
    if score >= 40:
        return "mid"
    return "low"


def get_browser_id(request) -> str:
    """A random ID for this browser, stored in its session. Created the first time it's needed."""
    if "browser_id" not in request.session:
        request.session["browser_id"] = uuid.uuid4().hex
    return request.session["browser_id"]


def own_analyses(request):
    """Only the analyses created by this browser."""
    return Analysis.objects.filter(owner=request.session.get("browser_id", "no-id-yet"))


def home(request):
    form = MatchForm(request.POST or None, request.FILES or None)
    error = None

    if request.method == "POST" and form.is_valid():
        resume = form.cleaned_data["resume"]
        job = form.cleaned_data["job_description"]
        try:
            result = analyze(resume, job)
        except MatcherError as exc:
            error = str(exc)
        else:
            saved = Analysis.create_from_result(get_browser_id(request), resume, job, result)
            return redirect("matcher:result_detail", pk=saved.pk)

    return render(request, "matcher/home.html", {"form": form, "error": error})


def latest_result(request):
    """/results/ without a number: open this browser's newest result, or go home if there is none."""
    latest = own_analyses(request).first()
    if latest is None:
        return redirect("matcher:home")
    return redirect("matcher:result_detail", pk=latest.pk)


def result_detail(request, pk):
    # Filtering by owner means another browser's result gives the friendly 404 page.
    analysis = get_object_or_404(own_analyses(request), pk=pk)
    result = analysis.to_result()
    return render(request, "matcher/results.html", {
        "analysis": analysis,
        "result": result,
        "score_level": score_level(result.match_score),
        "chat": analysis.messages.all(),
        "chat_url": reverse("matcher:chat", args=[analysis.pk]),
        "show_chat": True,
    })


def results_page_came_from(request, analyses):
    """If the user opened History from one of their results pages, return that page's address."""
    previous = urlparse(request.META.get("HTTP_REFERER", "")).path
    for item in analyses:
        if previous == reverse("matcher:result_detail", args=[item.pk]):
            return previous
    return None


def history(request):
    analyses = list(own_analyses(request))
    for item in analyses:
        item.level = score_level(item.match_score)
    return render(request, "matcher/history.html", {
        "analyses": analyses,
        "back_url": results_page_came_from(request, analyses),
    })


def delete_result(request, pk):
    """Delete one of this browser's results (and its chat, which is deleted with it)."""
    if request.method != "POST":
        return redirect("matcher:history")  # deleting only happens through the button's form
    analysis = get_object_or_404(own_analyses(request), pk=pk)
    analysis.delete()
    messages.success(request, "The result was deleted.")
    return redirect("matcher:history")


def chat(request, pk):
    """Receive one chat message for a saved analysis and return Gemini's reply as JSON."""
    if request.method != "POST":
        return redirect("matcher:result_detail", pk=pk)  # opened in the browser by mistake

    analysis = own_analyses(request).filter(pk=pk).first()
    if analysis is None:
        return JsonResponse({"error": "This result could not be found. Please run a new analysis."}, status=404)

    message = request.POST.get("message", "").strip()
    if not message:
        return JsonResponse({"error": "Please type a message."}, status=400)
    if len(message) > MAX_CHAT_CHARS:
        return JsonResponse({"error": f"Please keep your message under {MAX_CHAT_CHARS:,} characters."}, status=400)

    sent_at = timezone.now()
    history_items = [{"role": m.role, "text": m.text} for m in analysis.messages.all()]
    context = {
        "resume": analysis.resume_text,
        "job": analysis.job_description,
        "result": analysis.to_result().model_dump(),
    }
    try:
        reply = chat_reply(context, history_items, message)
    except MatcherError as exc:
        return JsonResponse({"error": str(exc)}, status=503)

    # Save the question and the answer only after a successful reply.
    ChatMessage.objects.create(analysis=analysis, role="user", text=message, created_at=sent_at)
    ChatMessage.objects.create(analysis=analysis, role="model", text=reply)
    return JsonResponse({"reply": reply})
