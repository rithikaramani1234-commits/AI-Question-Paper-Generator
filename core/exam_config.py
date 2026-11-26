def create_exam_pattern(total_marks, duration_minutes, sections):

    exam_pattern = {
        "total_marks": total_marks,
        "duration_minutes": duration_minutes,
        "sections": sections
    }

    return exam_pattern


def calculate_total_marks(sections):

    total = 0

    for section in sections:

        questions = section["questions_to_attempt"]
        marks = section["marks_per_question"]

        total += questions * marks

    return total


def validate_exam_pattern(exam_pattern):

    errors = []

    total_marks = exam_pattern["total_marks"]
    duration = exam_pattern["duration_minutes"]
    sections = exam_pattern["sections"]

    if total_marks <= 0:
        errors.append("Total marks must be greater than zero.")

    if duration <= 0:
        errors.append("Exam duration must be greater than zero.")

    if not sections:
        errors.append("At least one exam section is required.")

    for section in sections:

        required_fields = [
            "name",
            "questions_to_attempt",
            "questions_to_display",
            "marks_per_question"
        ]

        for field in required_fields:

            if field not in section:
                errors.append(
                    f"Missing {field} in {section.get('name', 'section')}."
                )

        if not all(field in section for field in required_fields):
            continue

        if section["questions_to_attempt"] <= 0:
            errors.append("Questions to attempt must be positive.")

        if section["questions_to_display"] < section["questions_to_attempt"]:
            errors.append(
                f"{section['name']}: Displayed questions cannot be fewer "
                "than questions to attempt."
            )

        if section["marks_per_question"] <= 0:
            errors.append("Marks per question must be positive.")

    if not errors:

        calculated_marks = calculate_total_marks(sections)

        if calculated_marks != total_marks:
            errors.append(
                f"Marks mismatch! Expected {total_marks}, "
                f"but section marks add up to {calculated_marks}."
            )

    return errors