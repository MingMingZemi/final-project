from difflib import SequenceMatcher
from io import BytesIO

import pdfplumber
import requests


def similar(a, b):
    """Check if two strings are similar using sequence matching."""
    return (a.lower() == b.lower()) or SequenceMatcher(
        None, a.lower(), b.lower()
    ).ratio() > 0.85


def get_label_text(page, input_field):
    """Gets the label text for a form field (usually the question)."""

    # Try to get label by 'for' attribute
    input_id = input_field.get_attribute("id")
    if input_id:
        label = page.locator(f"label[for='{input_id}']").first
        if label.count() > 0:
            return label.inner_text()

    # Fallback 1: Check for aria-label attribute
    label = input_field.get_attribute("aria-label")
    if label:
        return label

    # Fallback 2: Check for aria-labelledby attribute
    aria_labelledby = input_field.get_attribute("aria-labelledby")
    if aria_labelledby:
        label_ids = aria_labelledby.strip().split()
        label_texts = []
        for lid in label_ids:
            label_el = page.locator(f"[id='{lid}']")
            if label_el:
                label_texts.append(label_el.inner_text().strip())
        if label_texts:
            # Join multiple labels if they exist
            return " - ".join(label_texts)

    # Fallback 3: Traverse DOM to find closet label
    return input_field.evaluate(
        """el => {
        let node = el.parentElement;
        while (node) {
            let label = node.querySelector("label");
            let text = node.innerText.trim()
            if (label) return label.innerText.trim();
            if (text) return text;
            node = node.parentElement;
        }
        return null;
    }"""
    )


def match_faq_key(question_text, faq):
    """Tries to find matching keys from the question to the FAQ."""

    # Set to lowercase and ignore common words
    question = question_text.lower()
    ignore = {
        "of",
        "the",
        "in",
        "a",
        "an",
        "to",
        "your",
        "and",
        "on",
        "for",
        "with",
        "is",
        "you",
    }

    # Find the best matching key.
    score = []
    for key in faq.keys():
        key_words = [word for word in key.lower().split("_") if word not in ignore]
        match_count = sum(1 for word in key_words if word in question)
        if match_count > 0:
            score.append((match_count, key))
    score.sort(reverse=True)

    # Return the best match
    return score[0][1] if score else None


def download_to_text(cv_url):
    """Match CV with job description and return the fitting score."""
    response = requests.get(cv_url)
    if response.status_code != 200:
        raise ValueError(
            f"Failed to fetch CV from {cv_url}. Status code: {response.status_code}"
        )
    pdf_file = BytesIO(response.content)

    with pdfplumber.open(pdf_file) as pdf:
        cv_text = "\n".join(page.extract_text() for page in pdf.pages)
    return cv_text
