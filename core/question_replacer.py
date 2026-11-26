from core.gemini_service import generate_ai_json


def create_replacement_prompt(
    original_question,
    syllabus,
    number_of_alternatives=5
):

    prompt = f"""
You are an expert university examination question setter.

Generate exactly {number_of_alternatives} alternative questions
for the original question.

ORIGINAL QUESTION:
{original_question}

SYLLABUS:
{syllabus}

REQUIREMENTS:

1. Generate exactly {number_of_alternatives} alternatives.
2. Maintain the same marks as the original question.
3. Keep all questions within the given syllabus.
4. Maintain the same topic.
5. Maintain the same Bloom's Taxonomy level.
6. Maintain the same difficulty level.
7. Do not repeat the original question.
8. Make all alternatives meaningfully different.
9. Use clear academic language.

OUTPUT FORMAT:

Return ONLY valid JSON as a list.

Each alternative must contain:

- question_text
- marks
- topic
- bloom_level
- difficulty

Do not include explanations outside the JSON.
"""

    return prompt


def validate_replacements(
    alternatives,
    original_question,
    expected_count=5
):

    errors = []

    if not isinstance(alternatives, list):
        return ["AI response must be a list."]

    if len(alternatives) != expected_count:
        errors.append(
            f"Exactly {expected_count} alternatives are required."
        )

    for index, question in enumerate(alternatives, start=1):

        if not isinstance(question, dict):
            errors.append(
                f"Alternative {index} has an invalid format."
            )
            continue

        if not question.get("question_text", "").strip():
            errors.append(
                f"Alternative {index} has no question text."
            )

        fields_to_check = [
            "marks",
            "topic",
            "bloom_level",
            "difficulty"
        ]

        for field in fields_to_check:

            original_value = original_question.get(field)

            if original_value is not None:
                if question.get(field) != original_value:
                    errors.append(
                        f"Alternative {index} has incorrect {field}."
                    )

    return errors


def generate_replacement_questions(
    original_question,
    syllabus,
    number_of_alternatives=5
):

    prompt = create_replacement_prompt(
        original_question,
        syllabus,
        number_of_alternatives
    )

    alternatives = generate_ai_json(prompt)

    errors = validate_replacements(
        alternatives,
        original_question,
        number_of_alternatives
    )

    if errors:
        raise ValueError("\n".join(errors))

    return alternatives