QUESTION_TYPES = [
    "Text",
    "Diagram",
    "Numerical",
    "Equation",
    "MCQ"
]


def add_question(paper, section_index, question):
    """Add a teacher-written question to a section."""

    question.setdefault("question_type", "Text")

    paper["sections"][section_index]["questions"].append(question)

    return paper


def edit_question(paper, section_index, question_index, updated_question):
    """Update an existing question."""

    updated_question.setdefault("question_type", "Text")

    paper["sections"][section_index]["questions"][question_index] = (
        updated_question
    )

    return paper


def delete_question(paper, section_index, question_index):
    """Delete a question from a section."""

    paper["sections"][section_index]["questions"].pop(question_index)

    return paper


def add_or_question(
    paper,
    section_index,
    question_number,
    question_a,
    question_b
):
    """Add two alternatives belonging to one OR group."""

    group_name = f"Q{question_number}"

    question_type = question_a.get("question_type", "Text")

    question_a["question_number"] = question_number
    question_a["choice_group"] = group_name
    question_a["choice_label"] = "A"
    question_a["question_type"] = question_type

    question_b["question_number"] = question_number
    question_b["choice_group"] = group_name
    question_b["choice_label"] = "B"
    question_b["question_type"] = question_type

    questions = paper["sections"][section_index]["questions"]

    questions.extend([question_a, question_b])

    return paper