from django import forms

from .pdf_utils import PDFError, extract_text

MAX_CHARS = 20000  # about 8-10 pages of text; keeps requests fast and cheap
MIN_TYPED_CHARS = 50  # a typed description needs at least a few sentences


class MatchForm(forms.Form):
    resume = forms.FileField(
        label="Your resume (PDF)",
        required=False,  # optional, because the user can type their details instead
        widget=forms.FileInput(attrs={"accept": ".pdf,application/pdf"}),
    )
    resume_text = forms.CharField(
        label="Your experience and skills",
        required=False,
        max_length=MAX_CHARS,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 7,
            "placeholder": (
                "Describe your work experience, skills and education.\n"
                "Example: Staff nurse with 3 years in an ICU. Skilled in patient care, "
                "IV therapy and patient records. BSc Nursing, BLS certified."
            ),
        }),
        error_messages={
            "max_length": f"Your description is too long. Please keep it under {MAX_CHARS:,} characters.",
        },
    )
    job_description = forms.CharField(
        label="Job description",
        max_length=MAX_CHARS,
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 10,
            "placeholder": "Paste the job description here",
        }),
        error_messages={
            "required": "Please paste the job description.",
            "max_length": f"The job description is too long. Please keep it under {MAX_CHARS:,} characters.",
        },
    )

    def clean_resume(self):
        """If a PDF was uploaded, return its text. Otherwise return an empty string."""
        pdf = self.cleaned_data.get("resume")
        if not pdf:
            return ""
        try:
            text = extract_text(pdf)
        except PDFError as exc:
            raise forms.ValidationError(str(exc))
        if len(text) > MAX_CHARS:
            raise forms.ValidationError(
                f"Your resume is too long. Please keep it under {MAX_CHARS:,} characters (about 8 pages)."
            )
        return text

    def clean(self):
        """Use the PDF text if there is one, otherwise the typed description.

        The final text is stored in cleaned_data["resume"].
        """
        cleaned = super().clean()
        if self.errors.get("resume") or self.errors.get("resume_text"):
            return cleaned  # a problem was already reported on one of the fields

        pdf_text = cleaned.get("resume", "")
        typed_text = cleaned.get("resume_text", "")

        if pdf_text:
            return cleaned  # cleaned["resume"] already holds the PDF text
        if not typed_text:
            self.add_error("resume", "Please upload your resume as a PDF, or type your details instead.")
        elif len(typed_text) < MIN_TYPED_CHARS:
            self.add_error("resume_text", "Please add a bit more detail: a few sentences about your experience and skills.")
        else:
            cleaned["resume"] = typed_text
        return cleaned
