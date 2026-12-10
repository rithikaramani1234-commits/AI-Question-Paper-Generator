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

    return genai.Client(api_key=api_key)


def generate_ai_response(prompt, json_mode=False):

    client = get_gemini_client()

    max_retries = 3

    for attempt in range(max_retries):

        try:

            config = None

            if json_mode:
                config = {
                    "response_mime_type": "application/json"
                }

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=config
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

                time.sleep(2 ** (attempt + 1))
                continue

            raise RuntimeError(
                f"Gemini AI generation failed: {error}"
            )


def extract_json(response_text):

    response_text = response_text.strip()

    # Remove Markdown code fences
    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    ).strip()

    # First, try parsing the complete response
    try:
        return json.loads(response_text)

    except json.JSONDecodeError:
        pass

    # Find the first JSON array or object
    start = None

    for index, character in enumerate(response_text):

        if character in "[{":
            start = index
            break

    if start is None:
        raise ValueError("No JSON array or object found in Gemini response.")

    # Extract balanced JSON while respecting quoted strings
    stack = []
    inside_string = False
    escaped = False

    for index in range(start, len(response_text)):

        character = response_text[index]

        if inside_string:

            if escaped:
                escaped = False

            elif character == "\\":
                escaped = True

            elif character == '"':
                inside_string = False

            continue

        if character == '"':
            inside_string = True

        elif character in "[{":
            stack.append(character)

        elif character in "]}":

            if not stack:
                break

            opening = stack.pop()

            if (
                (opening == "[" and character != "]")
                or (opening == "{" and character != "}")
            ):
                raise ValueError("Malformed JSON structure.")

            if not stack:

                json_text = response_text[start:index + 1]

                return json.loads(json_text)

    raise ValueError("Gemini returned incomplete JSON.")


def generate_ai_json(prompt):

    response_text = generate_ai_response(
        prompt,
        json_mode=True
    )

    try:

        return extract_json(response_text)

    except json.JSONDecodeError as error:

    start = max(0, error.pos - 150)
    end = min(len(response_text), error.pos + 150)

    error_context = response_text[start:end]

    raise ValueError(
        f"Gemini JSON parsing failed: {error}\n"
        f"Problematic response section:\n{error_context}"
    )

except ValueError as error:
    
    raise ValueError(
        f"Gemini JSON parsing failed: {error}"
    )