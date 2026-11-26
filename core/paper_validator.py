def validate_paper(paper, exam_pattern):

    errors = []

    displayed_marks = 0
    question_count = 0
    seen_questions = set()

    sections = paper.get("sections", [])

    if not sections:
        errors.append("No sections found.")

    for section in sections:

        questions = section.get("questions", [])

        for question in questions:

            question_text = question.get(
                "question_text", ""
            ).strip()

            marks = question.get("marks", 0)

            if not question_text:
                errors.append("A question has no text.")
                continue

            if not isinstance(marks, (int, float)) or marks <= 0:
                errors.append(
                    f"Invalid marks for: {question_text}"
                )
                continue

            question_count += 1
            displayed_marks += marks

            normalized = question_text.lower()

            if normalized in seen_questions:
                errors.append(
                    f"Duplicate question: {question_text}"
                )

            seen_questions.add(normalized)

    expected_marks = exam_pattern.get("total_marks", 0)

    # Calculate marks students are expected to attempt.
    attempted_marks = 0

    for section in exam_pattern.get("sections", []):

        questions_to_attempt = section.get(
            "questions_to_attempt", 0
        )

        marks_per_question = section.get(
            "marks_per_question", 0
        )

        attempted_marks += (
            questions_to_attempt * marks_per_question
        )

    if attempted_marks != expected_marks:
        errors.append(
            f"Exam pattern error: Expected {expected_marks} marks, "
            f"but attempted marks add up to {attempted_marks}."
        )

    return {
        "is_valid": len(errors) == 0,
        "total_marks": attempted_marks,
        "displayed_marks": displayed_marks,
        "question_count": question_count,
        "errors": errors
    }


def validate_multiple_papers(papers, exam_pattern):

    results = []

    for paper in papers:

        result = validate_paper(paper, exam_pattern)

        results.append({
            "set_name": paper.get("set_name", "Unnamed Set"),
            "validation": result
        })

    return results