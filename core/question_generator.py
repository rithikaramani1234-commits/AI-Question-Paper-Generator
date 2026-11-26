from core.gemini_service import generate_ai_json


def create_generation_prompt(
    syllabus,
    previous_questions,
    exam_pattern,
    bloom_distribution,
    number_of_sets=3
):

    prompt = f"""
You are an expert university examination paper setter.

Generate exactly {number_of_sets} different question paper sets.

SYLLABUS:
{syllabus}

PREVIOUS YEAR QUESTIONS:
{previous_questions}

EXAMINATION PATTERN:
{exam_pattern}

BLOOM'S TAXONOMY DISTRIBUTION:
{bloom_distribution}

REQUIREMENTS:

1. Generate exactly {number_of_sets} different sets.
2. Follow the examination pattern strictly.
3. Generate questions only from the syllabus.
4. Consider previous-year question frequency.
5. Maintain balanced difficulty.
6. Follow the Bloom's Taxonomy distribution.
7. Maintain similar difficulty across all sets.
8. Avoid duplicate questions within each paper.
9. Include internal choices wherever required.
10. Students must answer only the required number
    of questions specified in the examination pattern.

IMPORTANT OR QUESTION RULES:

- Every OR pair must have the same question number.
- Both alternatives must have the same marks.
- Give both alternatives the same choice_group.
- Use choice_label "A" for the first alternative.
- Use choice_label "B" for the second alternative.
- Do not count both alternatives as compulsory questions.
- Do not create unnecessary OR choices.

OUTPUT FORMAT:

Return ONLY valid JSON.

Use this structure:

[
    {{
        "set_name": "Set A",
        "sections": [
            {{
                "section_name": "Part A",
                "questions": [
                    {{
                        "question_number": 1,
                        "question_text": "Example question",
                        "marks": 2,
                        "topic": "DNA",
                        "bloom_level": "Remember",
                        "difficulty": "Easy",
                        "choice_group": null,
                        "choice_label": null
                    }},
                    {{
                        "question_number": 2,
                        "question_text": "First alternative",
                        "marks": 10,
                        "topic": "DNA",
                        "bloom_level": "Understand",
                        "difficulty": "Medium",
                        "choice_group": "Q2",
                        "choice_label": "A"
                    }},
                    {{
                        "question_number": 2,
                        "question_text": "Second alternative",
                        "marks": 10,
                        "topic": "DNA",
                        "bloom_level": "Understand",
                        "difficulty": "Medium",
                        "choice_group": "Q2",
                        "choice_label": "B"
                    }}
                ]
            }}
        ]
    }}
]

Use the same structure for all sets.

Return valid JSON only.
"""

    return prompt


def parse_generated_papers(ai_response):

    if not isinstance(ai_response, list):
        raise ValueError("AI response must contain a list of papers.")

    return ai_response


def validate_generated_sets(papers, expected_sets=3):

    if not isinstance(papers, list):
        return False

    if len(papers) != expected_sets:
        return False

    for paper in papers:

        if "set_name" not in paper:
            return False

        if "sections" not in paper:
            return False

        for section in paper["sections"]:

            if "section_name" not in section:
                return False

            if "questions" not in section:
                return False

    return True


def generate_question_papers(
    syllabus,
    previous_questions,
    exam_pattern,
    bloom_distribution,
    number_of_sets=3
):

    prompt = create_generation_prompt(
        syllabus,
        previous_questions,
        exam_pattern,
        bloom_distribution,
        number_of_sets
    )

    response = generate_ai_json(prompt)

    papers = parse_generated_papers(response)

    if not validate_generated_sets(papers, number_of_sets):
        raise ValueError(
            "Generated question papers do not follow the required format."
        )

    return papers