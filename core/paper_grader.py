def grade_question_paper(paper, exam_pattern):

    score = 100
    feedback = []

    sections = paper.get("sections", [])

    total_questions = 0
    bloom_levels = set()
    difficulties = set()

    for section in sections:

        questions = section.get("questions", [])

        total_questions += len(questions)

        for question in questions:

            bloom = question.get("bloom_level", "Unknown")

            difficulty = question.get("difficulty", "Unknown")

            bloom_levels.add(bloom)

            difficulties.add(difficulty)

    # Check total marks
    actual_marks = sum(
        question.get("marks", 0)
        for section in sections
        for question in section.get("questions", [])
    )

    expected_marks = exam_pattern.get("total_marks", 0)

    if actual_marks != expected_marks:

        score -= 20

        feedback.append("Total marks do not match the exam pattern.")

    # Check question availability
    if total_questions == 0:

        score -= 30

        feedback.append("No questions found in the paper.")

    # Check Bloom's taxonomy
    if len(bloom_levels) < 3:

        score -= 15

        feedback.append(
            "The paper has limited Bloom's Taxonomy coverage."
        )

    # Check difficulty variation
    if len(difficulties) < 2:

        score -= 15

        feedback.append(
            "The paper has limited difficulty variation."
        )

    if not feedback:

        feedback.append("The question paper meets the basic quality checks.")

    return {
        "quality_score": max(score, 0),
        "total_questions": total_questions,
        "bloom_levels_found": list(bloom_levels),
        "difficulty_levels_found": list(difficulties),
        "feedback": feedback
    }


def compare_question_papers(papers, exam_pattern):

    results = []

    for paper in papers:

        grade = grade_question_paper(paper, exam_pattern)

        results.append({
            "set_name": paper.get("set_name", "Unnamed Set"),
            "grading_result": grade
        })

    return results