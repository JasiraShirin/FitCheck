# FitCheck

FitCheck is a web app that shows how well a resume fits a job.
Upload your resume (or type your details), paste a job description, and Google Gemini gives you a match score, your skill gaps, and resume bullet points rewritten for the role. You can then ask follow-up questions in a chat.

Built by **Jasira Shirin**.

## Features

- **Resume input:** upload a PDF, or type your experience and skills if you don't have one
- **Match score** from 0 to 100, shown as a colored progress bar
- **Matching skills** (green tags) and **missing skills** (red tags)
- **3–5 rewritten resume bullet points** that fit the job, with a Copy button
- **One-line summary** of the fit
- **Follow-up chat:** ask about your results (cover letter, interview questions, how to learn missing skills), with quick-question buttons. Each result keeps its own chat.
- **History:** past results are saved, with date and score. Each browser sees only its own history, and results can be deleted.
- **Honest answers:** Gemini is told to use only facts from the resume and never invent skills or experience
- **Validated AI output:** Gemini's reply must match a Pydantic schema. If it doesn't, the app retries once.
- **Friendly errors:** clear messages for empty inputs, scanned or broken PDFs, long text, no internet, rate limits and a busy AI service, plus custom error pages
- **Mobile-friendly** design with Bootstrap

## Tech stack

- Python, Django 5.2, SQLite
- Google Gemini API (`google-genai`) with structured JSON output
- Pydantic (result schema and validation)
- pypdf (reading PDF resumes)
- python-dotenv (settings from `.env`)
- Bootstrap 5, HTML, CSS, JavaScript

## How it works

```
User → Django (form, PDF reading) → Gemini API → validated result → saved in SQLite → results page + chat
```

The Gemini API is only called from the server (`matcher/services.py`), never from the browser, so the API key stays private.

## Run it on Windows

You need Python 3.10 or newer and a free Gemini API key from [Google AI Studio](https://aistudio.google.com/).

```powershell
# 1. Get the code
git clone https://github.com/JasiraShirin/FitCheck.git
cd FitCheck

# 2. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install the packages
pip install -r requirements.txt

# 4. Create your .env file, then fill it in (see below)
copy .env.example .env

# 5. Create the database and start the app
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

If PowerShell blocks `Activate.ps1`, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## .env values

| Name | What to put | Example |
|---|---|---|
| `GEMINI_API_KEY` | Your key from Google AI Studio | |
| `GEMINI_MODEL` | A Gemini Flash model name from AI Studio | `gemini-3.5-flash-lite` |
| `DJANGO_SECRET_KEY` | A long random string (see below) | |
| `DJANGO_DEBUG` | `True` on your computer, `False` on a live server | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names | `127.0.0.1,localhost` |

Never share your `.env` file or upload it to GitHub. It is already listed in `.gitignore`.

## Generate a DJANGO_SECRET_KEY

After installing the packages (step 3), run:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the printed text into `.env` after `DJANGO_SECRET_KEY=`.
