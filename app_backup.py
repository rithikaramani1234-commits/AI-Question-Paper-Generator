import streamlit as st
import json
import base64

from core.document_reader import (
    read_document,
    read_multiple_documents
)

from core.text_analyzer import analyze_text, extract_topics
from core.pyq_analyzer import extract_questions

from core.exam_config import (
    create_exam_pattern,
    validate_exam_pattern
)

from core.question_generator import generate_question_papers
from core.answer_generator import generate_answer_key
from core.question_replacer import generate_replacement_questions
from core.teacher_editor import (
    add_question,
    edit_question,
    delete_question,
    add_or_question,
    QUESTION_TYPES
)

from core.paper_validator import validate_multiple_papers

from database.database import (
    initialize_database,
    save_question_paper,
    save_answer_key,
    get_all_question_papers,
    get_answer_key,
    delete_question_paper
)


st.set_page_config(
    page_title="AI Question Paper Generator",
    page_icon="📚",
    layout="wide"
)

initialize_database()


# SESSION STATE

defaults = {
    "papers": [],
    "exam_pattern": None,
    "syllabus_text": "",
    "previous_text": "",
    "answer_keys": {},
    "selected_replacements": {},
    "uploaded_module_names": []
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# SIDEBAR

st.sidebar.title("📚 AI Question Paper Generator")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Upload Documents",
        "Syllabus Analysis",
        "Exam Configuration",
        "Question Generation",
        "Paper Validation",
        "Answer Keys",
        "Question Replacement",
        "Teacher Question Editor",
        "Saved Papers"
    ]
)


# DASHBOARD

if page == "Dashboard":

    st.title("📚 AI Question Paper Generator")

    st.write(
        "An intelligent system that generates balanced "
        "university question papers using Artificial Intelligence."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Generated Papers", len(st.session_state.papers))

    col2.metric("Answer Keys", len(st.session_state.answer_keys))

    col3.metric(
        "Exam Pattern",
        "Configured" if st.session_state.exam_pattern else "Not Set"
    )

    st.divider()

    st.subheader("Project Workflow")

    st.write("""
    1. Upload all syllabus modules.
    2. Upload previous-year question papers.
    3. Analyse the syllabus and previous questions.
    4. Configure the examination pattern.
    5. Generate three question paper sets.
    6. Validate the generated papers.
    7. Generate answer keys.
    8. Replace questions when required.
    9. Save and download the final papers.
    """)


# UPLOAD DOCUMENTS

elif page == "Upload Documents":

    st.title("📂 Upload Documents")

    st.subheader("Upload Syllabus Modules")

    syllabus_files = st.file_uploader(
        "Select all five module documents",
        type=["pdf", "docx", "txt", "xlsx", "csv"],
        accept_multiple_files=True,
        key="syllabus_upload"
    )

    if st.button("Process Syllabus Modules"):

        if not syllabus_files:

            st.warning("Please upload at least one syllabus document.")

        else:

            try:

                st.session_state.syllabus_text = (
                    read_multiple_documents(syllabus_files)
                )

                st.session_state.uploaded_module_names = [
                    file.name for file in syllabus_files
                ]

                st.success(
                    f"{len(syllabus_files)} syllabus documents processed!"
                )

            except Exception as error:

                st.error(f"Syllabus processing failed: {error}")

    if st.session_state.uploaded_module_names:

        st.subheader("Uploaded Modules")

        for index, name in enumerate(
            st.session_state.uploaded_module_names,
            start=1
        ):

            st.write(f"✅ Module {index}: {name}")

    st.divider()

    st.subheader("Upload Previous-Year Question Papers")

    pyq_files = st.file_uploader(
        "Select previous-year papers",
        type=["pdf", "docx", "txt", "xlsx", "csv"],
        accept_multiple_files=True,
        key="pyq_upload"
    )

    if st.button("Process Previous-Year Papers"):

        if not pyq_files:

            st.warning("Please upload at least one previous-year paper.")

        else:

            try:

                st.session_state.previous_text = (
                    read_multiple_documents(pyq_files)
                )

                st.success(
                    f"{len(pyq_files)} previous-year papers processed!"
                )

            except Exception as error:

                st.error(f"Document processing failed: {error}")

    st.divider()

    if st.session_state.syllabus_text:

        with st.expander("View Combined Syllabus"):

            st.text_area(
                "Combined syllabus content",
                st.session_state.syllabus_text,
                height=250
            )

    if st.session_state.previous_text:

        with st.expander("View Combined Previous-Year Questions"):

            st.text_area(
                "Previous-year content",
                st.session_state.previous_text,
                height=250
            )


# SYLLABUS ANALYSIS

elif page == "Syllabus Analysis":

    st.title("📊 Syllabus Analysis")

    if not st.session_state.syllabus_text:

        st.warning("Please upload the syllabus first.")

    else:

        total_words, frequency = analyze_text(
            st.session_state.syllabus_text
        )

        topics = extract_topics(frequency)

        st.metric("Total Words", total_words)

        st.subheader("Frequently Appearing Terms")

        st.bar_chart(dict(topics[:10]))

        st.subheader("Previous-Year Question Analysis")

        if st.session_state.previous_text:

            questions = extract_questions(
                st.session_state.previous_text
            )

            st.metric("Extracted Questions", len(questions))

            for index, question in enumerate(questions, 1):

                st.write(f"{index}. {question}")

        else:

            st.info("Upload previous-year papers to analyse questions.")


# EXAM CONFIGURATION

elif page == "Exam Configuration":

    st.title("⚙️ Exam Configuration")

    total_marks = st.number_input(
        "Total Examination Marks",
        min_value=1,
        value=100
    )

    duration = st.number_input(
        "Exam Duration (minutes)",
        min_value=1,
        value=180
    )

    number_of_sections = st.number_input(
        "Number of Sections",
        min_value=1,
        max_value=5,
        value=2
    )

    sections = []

    for i in range(int(number_of_sections)):

        st.subheader(f"Section {i + 1}")

        name = st.text_input(
            "Section Name",
            value=f"Part {chr(65 + i)}",
            key=f"section_name_{i}"
        )

        col1, col2, col3 = st.columns(3)

        attempt = col1.number_input(
            "Questions to Attempt",
            min_value=1,
            value=5,
            key=f"attempt_{i}"
        )

        display = col2.number_input(
            "Questions to Display",
            min_value=1,
            value=5,
            key=f"display_{i}"
        )

        marks = col3.number_input(
            "Marks per Question",
            min_value=1,
            value=2,
            key=f"marks_{i}"
        )

        sections.append({
            "name": name,
            "questions_to_attempt": attempt,
            "questions_to_display": display,
            "marks_per_question": marks
        })

    if st.button("Save Exam Pattern"):

        pattern = create_exam_pattern(
            total_marks,
            duration,
            sections
        )

        errors = validate_exam_pattern(pattern)

        if errors:

            for error in errors:
                st.error(error)

        else:

            st.session_state.exam_pattern = pattern

            st.success("Exam pattern saved successfully!")


# QUESTION GENERATION

elif page == "Question Generation":

    st.title("🤖 AI Question Paper Generation")

    if not st.session_state.syllabus_text:

        st.warning("Please upload the syllabus first.")

    elif not st.session_state.exam_pattern:

        st.warning("Please configure the exam pattern first.")

    else:

        st.subheader("Bloom's Taxonomy Distribution")

        bloom_levels = [
            "Remember",
            "Understand",
            "Apply",
            "Analyze",
            "Evaluate",
            "Create"
        ]

        bloom_distribution = {}

        for level in bloom_levels:

            bloom_distribution[level] = st.slider(
                f"{level} (%)",
                0,
                100,
                0,
                key=f"bloom_{level}"
            )

        if sum(bloom_distribution.values()) != 100:

            st.warning("Percentages must add up to 100.")

        if st.button("Generate Three Question Papers"):

            if sum(bloom_distribution.values()) != 100:

                st.error("Please make the distribution equal to 100%.")

            else:

                with st.spinner("Gemini AI is generating papers..."):

                    try:

                        papers = generate_question_papers(
                            st.session_state.syllabus_text,
                            st.session_state.previous_text,
                            st.session_state.exam_pattern,
                            bloom_distribution,
                            number_of_sets=3
                        )

                        st.session_state.papers = papers
                        st.session_state.answer_keys = {}
                        st.session_state.selected_replacements = {}

                        st.success("Three papers generated successfully!")

                    except Exception as error:

                        st.error(f"Generation failed: {error}")

        for paper in st.session_state.papers:

            st.divider()

            st.subheader(paper["set_name"])

            for section in paper["sections"]:

                st.write(f"### {section['section_name']}")

                for question in section["questions"]:

                    st.write(
                        f"**Q{question.get('question_number')}. "
                        f"{question.get('question_text')}**"
                    )

                    st.caption(
                        f"Marks: {question.get('marks')} | "
                        f"Topic: {question.get('topic')} | "
                        f"Bloom: {question.get('bloom_level')} | "
                        f"Difficulty: {question.get('difficulty')}"
                    )


# PAPER VALIDATION

elif page == "Paper Validation":

    st.title("✅ Paper Validation")

    if not st.session_state.papers:

        st.warning("Generate question papers first.")

    else:

        results = validate_multiple_papers(
            st.session_state.papers,
            st.session_state.exam_pattern
        )

        for result in results:

            st.subheader(result["set_name"])

            validation = result["validation"]

            if validation["is_valid"]:
                st.success("Paper passed validation.")
            else:
                st.error("Paper has validation errors.")

            col1, col2 = st.columns(2)

            col1.metric("Total Marks", validation["total_marks"])
            col2.metric("Question Count", validation["question_count"])

            for error in validation["errors"]:
                st.warning(error)


# ANSWER KEYS

elif page == "Answer Keys":

    st.title("📝 Answer Key Generation")

    if not st.session_state.papers:

        st.warning("Generate question papers first.")

    else:

        paper_names = [
            paper["set_name"] for paper in st.session_state.papers
        ]

        selected_name = st.selectbox(
            "Select Question Paper",
            paper_names
        )

        selected_paper = next(
            paper for paper in st.session_state.papers
            if paper["set_name"] == selected_name
        )

        if st.button("Generate Answer Key"):

            with st.spinner("Gemini AI is preparing the answer key..."):

                try:

                    answers = generate_answer_key(
                        selected_paper,
                        st.session_state.syllabus_text
                    )

                    st.session_state.answer_keys[selected_name] = answers

                    st.success("Answer key generated successfully!")

                except Exception as error:

                    st.error(f"Answer generation failed: {error}")

        answers = st.session_state.answer_keys.get(selected_name)

        if answers:

            for answer in answers:

                st.divider()

                st.subheader(
                    f"Question {answer.get('question_number')}"
                )

                st.write(answer.get("question_text", ""))

                st.write("**Model Answer:**")
                st.write(answer.get("model_answer", ""))

                st.write("**Important Keywords:**")
                st.write(answer.get("important_keywords", []))

                st.write("**Marking Scheme:**")
                st.write(answer.get("marking_scheme", ""))


# QUESTION REPLACEMENT

elif page == "Question Replacement":

    st.title("🔄 Question Replacement")

    if not st.session_state.papers:

        st.warning("Generate question papers first.")

    else:

        paper_names = [
            paper["set_name"] for paper in st.session_state.papers
        ]

        selected_name = st.selectbox(
            "Select Question Paper",
            paper_names
        )

        selected_paper = next(
            paper for paper in st.session_state.papers
            if paper["set_name"] == selected_name
        )

        question_options = []

        for section_index, section in enumerate(
            selected_paper["sections"]
        ):

            for question_index, question in enumerate(
                section["questions"]
            ):

                question_options.append(
                    (section_index, question_index, question)
                )

        selected_index = st.selectbox(
            "Select a question to replace",
            range(len(question_options)),
            format_func=lambda i: (
                f"Q{question_options[i][2].get('question_number')}: "
                f"{question_options[i][2].get('question_text')}"
            )
        )

        section_index, question_index, original_question = (
            question_options[selected_index]
        )

        st.info(original_question["question_text"])

        if st.button("Generate Five Alternatives"):

            with st.spinner("Generating alternatives..."):

                try:

                    alternatives = generate_replacement_questions(
                        original_question,
                        st.session_state.syllabus_text,
                        number_of_alternatives=5
                    )

                    st.session_state.selected_replacements = {
                        "paper_name": selected_name,
                        "section_index": section_index,
                        "question_index": question_index,
                        "alternatives": alternatives
                    }

                    st.success("Five alternatives generated!")

                except Exception as error:

                    st.error(f"Replacement failed: {error}")

        replacement_data = st.session_state.selected_replacements

        if (
            replacement_data
            and replacement_data.get("paper_name") == selected_name
        ):

            alternatives = replacement_data["alternatives"]

            alternative_index = st.radio(
                "Choose an alternative",
                range(len(alternatives)),
                format_func=lambda i: (
                    f"Alternative {i + 1}: "
                    f"{alternatives[i]['question_text']}"
                )
            )

            if st.button("Replace Original Question"):

                selected_alternative = alternatives[alternative_index]

                selected_paper["sections"][section_index][
                    "questions"
                ][question_index] = {
                    **selected_alternative,
                    "question_number": original_question.get(
                        "question_number"
                    )
                }

                st.session_state.papers[
                    paper_names.index(selected_name)
                ] = selected_paper

                st.session_state.selected_replacements = {}

                st.success("Question replaced successfully!")




# TEACHER QUESTION EDITOR

elif page == "Teacher Question Editor":

    st.title("✏️ Teacher Question Editor")
    st.write(
        "Edit AI-generated questions, add teacher-written questions, "
        "create OR choices, or remove unwanted questions."
    )

    if not st.session_state.papers:
        st.warning("Generate question papers first.")
    else:
        paper_names = [
            paper.get("set_name", f"Set {i + 1}")
            for i, paper in enumerate(st.session_state.papers)
        ]

        selected_name = st.selectbox(
            "Select Question Paper",
            paper_names,
            key="teacher_editor_paper"
        )

        paper_index = paper_names.index(selected_name)
        selected_paper = st.session_state.papers[paper_index]

        section_names = [
            section.get("section_name", f"Section {i + 1}")
            for i, section in enumerate(selected_paper.get("sections", []))
        ]

        if not section_names:
            st.warning("This paper has no sections.")
        else:
            selected_section_name = st.selectbox(
                "Select Section",
                section_names,
                key="teacher_editor_section"
            )
            section_index = section_names.index(selected_section_name)
            questions = selected_paper["sections"][section_index]["questions"]

            st.subheader("Questions in this section")
            for i, question in enumerate(questions):
                choice_label = question.get("choice_label")
                choice_text = f" (Choice {choice_label})" if choice_label else ""
                st.write(
                    f"**Q{question.get('question_number', i + 1)}"
                    f"{choice_text}.** {question.get('question_text', '')}"
                    f" — {question.get('marks', 0)} marks"
                    f" | Type: {question.get('question_type', 'Text')}"
                )
                if question.get("question_type") == "MCQ":
                    options = question.get("mcq_options", [])

                    for index, option in enumerate(options):
                        st.write(f"{chr(65 + index)}. {option}")

                    st.write(
                        f"Correct Answer: {question.get('correct_answer', '')}"
                    )
                if question.get("diagram_image"):
                    image_bytes = base64.b64decode(
                        question["diagram_image"]
                    )
                    st.image(image_bytes, caption="Question Diagram", width=400)

            st.divider()
            action = st.radio(
                "Choose an action",
                ["Edit a question", "Add a new question",
                 "Add an OR pair", "Delete a question"],
                horizontal=True,
                key="teacher_editor_action"
            )

            if action == "Edit a question":
                if not questions:
                    st.info("There are no questions to edit.")
                else:
                    q_index = st.selectbox(
                        "Choose question",
                        range(len(questions)),
                        format_func=lambda i: (
                            f"Q{questions[i].get('question_number', i + 1)}: "
                            f"{questions[i].get('question_text', '')[:90]}"
                        ),
                        key="edit_question_index"
                    )
                    old_q = questions[q_index]

                    with st.form("edit_teacher_question_form"):
                        new_text = st.text_area(
                            "Question text",
                            value=old_q.get("question_text", "")
                        )
                        current_type = old_q.get("question_type", "Text")

                        new_question_type = st.selectbox(
                            "Question Type",
                            QUESTION_TYPES,
                            index=(
                                QUESTION_TYPES.index(current_type)
                                if current_type in QUESTION_TYPES else 0
                            )
                        )
                        col1, col2, col3 = st.columns(3)
                        new_marks = col1.number_input(
                            "Marks", min_value=1,
                            value=max(1, int(old_q.get("marks", 1)))
                        )
                        new_topic = col2.text_input(
                            "Topic", value=old_q.get("topic", "")
                        )
                        new_difficulty = col3.selectbox(
                            "Difficulty",
                            ["Easy", "Medium", "Hard"],
                            index=["Easy", "Medium", "Hard"].index(
                                old_q.get("difficulty", "Medium")
                                if old_q.get("difficulty", "Medium")
                                in ["Easy", "Medium", "Hard"] else "Medium"
                            )
                        )
                        bloom_options = [
                            "Remember", "Understand", "Apply",
                            "Analyze", "Evaluate", "Create"
                        ]
                        current_bloom = old_q.get("bloom_level", "Understand")
                        bloom_index = (
                            bloom_options.index(current_bloom)
                            if current_bloom in bloom_options else 1
                        )
                        new_bloom = st.selectbox(
                            "Bloom's Taxonomy Level",
                            bloom_options,
                            index=bloom_index
                        )
                        save_edit = st.form_submit_button("Save question changes")

                    if save_edit:
                        if not new_text.strip():
                            st.error("Question text cannot be empty.")
                        else:
                            updated = {
                                **old_q,
                                "question_text": new_text.strip(),
                                "question_type": new_question_type,
                                "marks": int(new_marks),
                                "topic": new_topic.strip(),
                                "difficulty": new_difficulty,
                                "bloom_level": new_bloom
                            }
                            edit_question(
                                selected_paper, section_index, q_index, updated
                            )
                            st.session_state.papers[paper_index] = selected_paper
                            st.success("Question updated successfully.")
                            st.rerun()

            elif action == "Add a new question":
                with st.form("add_teacher_question_form"):
                    question_number = st.number_input(
                        "Question number",
                        min_value=1,
                        value=len(questions) + 1
                    )
                    question_text = st.text_area("Enter your question")
                    diagram_file = None

                    if question_type == "Diagram":
                        diagram_file = st.file_uploader(
                            "Upload question diagram",
                            type=["png", "jpg", "jpeg"],
                            key="new_question_diagram"
                        )
                    question_type = st.selectbox(
                        "Question Type",
                        QUESTION_TYPES,
                        key="new_question_type"
                    )
                    mcq_options = []
                    correct_answer = None

                    if question_type == "MCQ":
                        st.write("Enter the four options:")

                        option_a = st.text_input("Option A", key="mcq_option_a")
                        option_b = st.text_input("Option B", key="mcq_option_b")
                        option_c = st.text_input("Option C", key="mcq_option_c")
                        option_d = st.text_input("Option D", key="mcq_option_d")

                        correct_answer = st.selectbox(
                            "Correct Answer",
                            ["A", "B", "C", "D"],
                            key="mcq_correct_answer"
                        )

                        mcq_options = [
                            option_a,
                            option_b,
                            option_c,
                            option_d
                        ]

                    col1, col2, col3 = st.columns(3)
                    marks = col1.number_input("Marks", min_value=1, value=2)
                    topic = col2.text_input("Topic")
                    difficulty = col3.selectbox(
                        "Difficulty", ["Easy", "Medium", "Hard"]
                    )
                    bloom = st.selectbox(
                        "Bloom's Taxonomy Level",
                        ["Remember", "Understand", "Apply",
                         "Analyze", "Evaluate", "Create"]
                    )
                    add_submit = st.form_submit_button("Add question")

                if add_submit:
                    if not question_text.strip():
                        st.error("Please enter the question text.")
                    else:
                        new_question = {
                            "question_number": int(question_number),
                            "question_text": question_text.strip(),
                            "question_type": question_type,
                            "marks": int(marks),
                            "topic": topic.strip(),
                            "difficulty": difficulty,
                            "bloom_level": bloom,
                            "diagram_image": (
                                base64.b64encode(diagram_file.getvalue()).decode("utf-8")
                                if diagram_file else None
                            ),
                            "choice_group": None,
                            "choice_label": None,
                            "mcq_options": mcq_options,
                            "correct_answer": correct_answer
                            
                            }
                        add_question(selected_paper, section_index, new_question)
                        st.session_state.papers[paper_index] = selected_paper
                        st.success("Your question has been added.")
                        st.rerun()

            elif action == "Add an OR pair":
                with st.form("add_teacher_or_pair_form"):
                    q_number = st.number_input(
                        "Question number for the OR pair",
                        min_value=1,
                        value=len(questions) + 1
                    )
                    or_marks = st.number_input("Marks for each alternative", min_value=1, value=10)
                    question_type = st.selectbox(
                        "Question Type",
                        QUESTION_TYPES,
                        key="or_question_type"
                    )
                    topic = st.text_input("Topic")
                    difficulty = st.selectbox(
                        "Difficulty", ["Easy", "Medium", "Hard"]
                    )
                    bloom = st.selectbox(
                        "Bloom's Taxonomy Level",
                        ["Remember", "Understand", "Apply",
                         "Analyze", "Evaluate", "Create"]
                    )
                    question_a = st.text_area("Alternative A")
                    question_b = st.text_area("Alternative B")
                    or_submit = st.form_submit_button("Add OR alternatives")

                if or_submit:
                    if not question_a.strip() or not question_b.strip():
                        st.error("Enter both alternatives.")
                    else:
                        common = {
                            "question_number": int(q_number),
                            "question_type": question_type,
                            "marks": int(or_marks),
                            "topic": topic.strip(),
                            "difficulty": difficulty,
                            "bloom_level": bloom
                        }
                        q_a = {
                            **common,
                            "question_text": question_a.strip()
                        }
                        q_b = {
                            **common,
                            "question_text": question_b.strip()
                        }
                        add_or_question(
                            selected_paper, section_index,
                            int(q_number), q_a, q_b
                        )
                        st.session_state.papers[paper_index] = selected_paper
                        st.success("OR pair added successfully.")
                        st.rerun()

            elif action == "Delete a question":
                if not questions:
                    st.info("There are no questions to delete.")
                else:
                    delete_index = st.selectbox(
                        "Choose question to delete",
                        range(len(questions)),
                        format_func=lambda i: (
                            f"Q{questions[i].get('question_number', i + 1)}: "
                            f"{questions[i].get('question_text', '')[:90]}"
                        ),
                        key="delete_question_index"
                    )
                    if st.button("Delete selected question"):
                        delete_question(
                            selected_paper, section_index, delete_index
                        )
                        st.session_state.papers[paper_index] = selected_paper
                        st.success("Question deleted.")
                        st.rerun()

    st.info(
        "Teacher edits are held in the current app session. "
        "Use the Save feature in the Saved Papers section once it is implemented."
    )


# SAVED PAPERS


elif page == "Saved Papers":

    st.title("💾 Saved Question Papers")

    saved_papers = get_all_question_papers()

    if not saved_papers:

        st.info("No saved question papers found.")

    else:

        for paper in saved_papers:

            st.divider()

            st.write(paper)