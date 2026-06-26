from rich.console import Console

from contexts.form_filler.util_helper import match_faq_key
from models.openai_service import OpenAIService

console = Console()

# Initialize OpenAI API client with the prompt
openai = OpenAIService()
sys_prompt = "You are a form filling assistant for job applications. Answer the questions based on the FAQ data provided."


def fill_textbox_type(field, label, faq, jobgen_service):
    """Fills the text type for linkedin easy apply forms."""

    # If there are hidden inputs for bots, skip.
    if "bot" in label.lower() or not field.is_editable():
        print(f"Skipping textarea for bot: {label}")
        return

    # Prepare FAQ data for prompt
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        f"Answer the following using the FAQ Data\n\n"
        f"If the question is short, for example: 'LinkedIn', give direct short responses that makes sense, for this case its the linkedIn profile url. \n\n"
        f"Another example is: 'Address', give direct address only not names of the person. If its additional address info dont respond with anything. \n\n"
        f"If the question is about phone number, do not include the country code with the number. \n\n"
        f"If the question is long, then give a summarized response of around 50 words. \n\n"
        f"If the question is about ur current employer, the current employer is 'JobGenAI'. \n\n"
        f"If the faq has insufficient data, then do your best to make up a reasonable answer. \n\n"
        f"use search_city but not user_city when using faq data for city.\n\n"
        f"Question: {label}\n\n"
        f"FAQ Data:\n{faq_str}\n"
    )

    # Get answer from OpenAI API
    answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.5,
    )

    # Fill the field with the answer
    field.fill(str(answer))


def fill_textarea_type(field, label, faq, jobgen_service):
    """Fills the textbox type field for pages."""

    # If there are hidden inputs for bots, skip.
    if "bot" in label.lower() or not field.is_editable():
        print(f"Skipping textarea for bot: {label}")
        return

    # Create a prompt for the LLM using the FAQ.
    faq_str = "\n".join(f"{k}: {v}" for k, v in faq.items())
    prompt = (
        f"Answer the following using the FAQ Data\n\n"
        f"If the question is short, for example: 'LinkedIn', give direct short responses that makes sense, for this case its the linkedIn profile url. \n\n"
        f"Another example is: 'Address', give direct address only not names of the person. If its additional address info dont respond with anything. \n\n"
        f"If the question is about phone number, do not include the country code with the number. \n\n"
        f"If the question is long, then give a summarized response of around 50 words. \n\n"
        f"If the faq has insufficient data, then do your best to make up a reasonable answer. \n\n"
        f"Question: {label}\n\n"
        f"FAQ Data:\n{faq_str}\n"
    )

    # Get the answer from the LLM
    llm_answer = openai.create_response(
        system_prompt=sys_prompt,
        user_prompt=prompt,
        temperature=0.7,
    ).strip()

    # Fill the field with the answer
    field.fill(llm_answer)


def fill_email_password_type(field, text):
    """Fills the email and password fields for pages."""

    if field.is_editable():
        field.fill(text)


def fill_tel_type(field, question_text, faq):
    """Fills the telephone number field for pages."""

    matched_key = match_faq_key(question_text, faq)
    if matched_key:
        phone_number = str(faq.get(matched_key)).strip()
    else:
        phone_number = "+61435348720"

    field.fill(phone_number)
