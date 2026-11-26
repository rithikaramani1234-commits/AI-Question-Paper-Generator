import streamlit as st
import time
import json
import re
from google import genai


def get_gemini_client():

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key not found. "
            "Please configure secrets.toml."
        )

    client = genai.Client(api_key=api_key)

    return client


def generate_ai_response(prompt):

    client = get_gemini_client()

    max_retries = 3

    for attempt in range(max_retries):

        try:

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )

            if not response.text:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            return response.text

        except Exception as error:

            error_message = str(error).upper()

            temporary_errors = [
                "503",
                "UNAVAILABLE",
                "429",
                "RESOURCE_EXHAUSTED",
                "500",
                "INTERNAL",
                "DEADLINE_EXCEEDED"
            ]

            is_temporary = any(
                code in error_message
                for code in temporary_errors
            )

            if is_temporary and attempt < max_retries - 1:

                wait_time = 2 ** (attempt + 1)

                time.sleep(wait_time)

                continue

            raise RuntimeError(
                f"Gemini AI generation failed: {error}"
            )


def generate_ai_json(prompt):

    response_text = generate_ai_response(prompt)

    # Remove Markdown JSON code fences

    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text.strip(),
        flags=re.IGNORECASE
    )

    try:

        return json.loads(response_text)

    except json.JSONDecodeError:

        raise ValueError(
            "Gemini did not return valid JSON. "
            "Please try generating again."
        )