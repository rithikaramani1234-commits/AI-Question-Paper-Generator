from core.gemini_service import generate_ai_json


def create_answer_prompt(question_paper, syllabus):

    prompt = f"""
You are an expert university faculty member.

Generate a complete answer key for the following question paper.

QUESTION PAPER:
{question_paper}

SYLLABUS:
{syllabus}

INSTRUCTIONS:

1. Answer every question.
2. Follow the marks allocated to each question.
3. Provide detailed answers for higher-mark questions.
4. Use scientifically accurate information.
5. Include important keywords.
6. Provide step-by-step solutions for numerical questions.
7. Include diagrams or flowcharts where appropriate.
8. Provide a marking scheme for every answer.
9. Do not skip any question.

OUTPUT FORMAT:

Return ONLY valid JSON as a list.

Each answer must contain:

- question_number
- question_text
- marks
- model_answer
- important_keywords
- marking_scheme

Do not include explanations outside the JSON.
"""

    return prompt


def generate_answer_key(question_paper, syllabus):

    prompt = create_answer_prompt(
        question_paper,
        syllabus
    )

    answers = generate_ai_json(prompt)

    if not isinstance(answers, list):
        raise ValueError("Invalid answer key format.")

    return answers


def validate_answer_key(answers, questions):

    if len(answers) != len(questions):
        return False

    for answer in answers:

        required_fields = [
            "question_number",
            "model_answer",
            "marking_scheme"
        ]

        for field in required_fields:

            if field not in answer:
                return False

    return True