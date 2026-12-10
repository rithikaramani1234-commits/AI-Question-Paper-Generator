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

# ==========================================
# MODERN UI DESIGN
# ==========================================

st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #F6F7FB;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 10px;
}

[data-testid="stSidebar"] [role="radio"] {
    background-color: transparent;
    padding: 12px;
    border-radius: 10px;
}

/* Headings */
h1 {
    color: #172554 !important;
    font-weight: 750 !important;
}

h2, h3 {
    color: #26376B !important;
    font-weight: 650 !important;
}

/* Paragraphs */
p, label {
    color: #475569;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: white;
    padding: 22px;
    border-radius: 15px;
    border: 1px solid #E5E7EB;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #4056D8, #7865E8);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    background: #293DAA;
    border: none;
    transform: translateY(-2px);
}

/* Upload sections */
[data-testid="stFileUploader"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
    border: 1px dashed #A5B4FC;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    border-radius: 9px;
    border: 1px solid #D9DFF0;
}

/* Expanders */
[data-testid="stExpander"] {
    background: white;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}

/* Dividers */
hr {
    border-color: #E2E8F0;
}

</style>
""", unsafe_allow_html=True)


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

    st.markdown("""
        <div style="background: linear-gradient(120deg, #172554, #4F46E5);
                    padding: 35px; border-radius: 18px; margin-bottom: 25px;">
            <h1 style="color: white !important; margin-bottom: 8px;">
                Welcome to AI Question Paper Generator
            </h1>
            <p style="color: #E0E7FF !important; font-size: 17px;">
                Generate, manage and validate examination papers intelligently.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.subheader("Dashboard Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Generated Papers", len(st.session_state.papers))

    with col2:
        st.metric("Uploaded Modules", len(st.session_state.uploaded_module_names))

    with col3:
        st.metric(
            "Exam Pattern",
            "Configured" if st.session_state.exam_pattern else "Not Configured"
        )

    st.markdown("---")

    st.subheader("How It Works")

    steps = [
        ("01", "Upload Documents", "Upload syllabus and previous question papers."),
        ("02", "Configure Exam", "Set marks, question types and exam pattern."),
        ("03", "Generate Papers", "Generate three AI-powered question papers."),
        ("04", "Validate Papers", "Check marks, question distribution and structure."),
        ("05", "Review & Edit", "Modify questions and prepare final papers.")
    ]

    for number, title, description in steps:
        st.markdown(f"""
            <div style="background: white; padding: 18px 22px;
                        border-radius: 12px; margin-bottom: 12px;
                        border: 1px solid #E2E8F0;">
                <div style="display: flex; align-items: center;">
                    <div style="background: #E0E7FF; color: #3730A3;
                                padding: 10px 14px; border-radius: 10px;
                                font-weight: bold; margin-right: 18px;">
                        {number}
                    </div>
                    <div>
                        <h4 style="margin: 0; color: #172554;">{title}</h4>
                        <p style="margin: 4px 0 0; color: #64748B;">
                            {description}
                        </p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.info("Get started by uploading your syllabus and previous question papers.")


# UPLOAD DOCUMENTS

elif page == "Upload Documents":

    st.title("📂 Document Centre")
    st.caption("Upload and manage your syllabus modules and previous-year question papers.")

    st.markdown("---")

    # SYLLABUS UPLOAD
    st.subheader("📘 Syllabus Documents")
    st.write("Upload your syllabus modules to provide the content for question generation.")

    with st.container(border=True):

        st.markdown("#### Upload Syllabus Modules")
        st.caption("Supported formats: PDF, DOCX, TXT, XLSX, CSV")

        syllabus_files = st.file_uploader(
            "Choose syllabus files",
            type=["pdf", "docx", "txt", "xlsx", "csv"],
            accept_multiple_files=True,
            key="syllabus_upload"
        )

        if syllabus_files:
            st.info(f"{len(syllabus_files)} file(s) selected.")

        if st.button("📥 Process Syllabus Modules", use_container_width=True):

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
                        f"Successfully processed {len(syllabus_files)} syllabus documents!"
                    )

                except Exception as error:
                    st.error(f"Syllabus processing failed: {error}")

        if st.session_state.uploaded_module_names:

            st.markdown("##### ✅ Processed Syllabus Modules")

            for index, name in enumerate(
                st.session_state.uploaded_module_names,
                start=1
            ):
                st.write(f"**Module {index}:** {name}")

    st.markdown("<br>", unsafe_allow_html=True)

    # PREVIOUS YEAR QUESTION PAPERS
    st.subheader("📝 Previous-Year Question Papers")
    st.write("Upload previous examination papers to analyse question patterns.")

    with st.container(border=True):

        st.markdown("#### Upload Previous-Year Papers")
        st.caption("Supported formats: PDF, DOCX, TXT, XLSX, CSV")

        pyq_files = st.file_uploader(
            "Choose previous-year papers",
            type=["pdf", "docx", "txt", "xlsx", "csv"],
            accept_multiple_files=True,
            key="pyq_upload"
        )

        if pyq_files:
            st.info(f"{len(pyq_files)} file(s) selected.")

        if st.button("📥 Process Previous-Year Papers", use_container_width=True):

            if not pyq_files:
                st.warning("Please upload at least one previous-year paper.")

            else:
                try:
                    st.session_state.previous_text = (
                        read_multiple_documents(pyq_files)
                    )

                    st.success(
                        f"Successfully processed {len(pyq_files)} previous-year papers!"
                    )

                except Exception as error:
                    st.error(f"Document processing failed: {error}")

    st.markdown("---")

    # DOCUMENT PREVIEW
    st.subheader("📋 Document Preview")

    col1, col2 = st.columns(2)

    with col1:
        if st.session_state.syllabus_text:

            with st.expander("📘 View Combined Syllabus"):
                st.text_area(
                    "Combined syllabus content",
                    st.session_state.syllabus_text,
                    height=250
                )

        else:
            st.info("No syllabus documents processed yet.")

    with col2:
        if st.session_state.previous_text:

            with st.expander("📝 View Previous-Year Questions"):
                st.text_area(
                    "Combined previous-year content",
                    st.session_state.previous_text,
                    height=250
                )

        else:
            st.info("No previous-year papers processed yet.")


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
    st.caption("Customise examination settings, sections and question distribution.")

    st.markdown("---")

    # BASIC EXAM DETAILS
    st.subheader("📋 General Examination Details")

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:
            total_marks = st.number_input(
                "Total Examination Marks",
                min_value=1,
                value=100
            )

        with col2:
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

    st.markdown("<br>", unsafe_allow_html=True)

    # SECTION CONFIGURATION
    st.subheader("📝 Section Configuration")
    st.caption("Define the number of questions and marks for each section.")

    sections = []

    for i in range(int(number_of_sections)):

        with st.container(border=True):

            st.markdown(f"### Section {i + 1}")

            name = st.text_input(
                "Section Name",
                value=f"Part {chr(65 + i)}",
                key=f"section_name_{i}"
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                attempt = st.number_input(
                    "Questions to Attempt",
                    min_value=1,
                    value=5,
                    key=f"attempt_{i}"
                )

            with col2:
                display = st.number_input(
                    "Questions to Display",
                    min_value=1,
                    value=5,
                    key=f"display_{i}"
                )

            with col3:
                marks = st.number_input(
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

    st.markdown("---")

    # EXAM SUMMARY
    st.subheader("📊 Examination Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Marks", total_marks)

    with col2:
        st.metric("Duration", f"{duration} min")

    with col3:
        st.metric("Total Sections", number_of_sections)

    st.markdown("<br>", unsafe_allow_html=True)

    # SAVE EXAM PATTERN
    if st.button("💾 Save Exam Pattern", use_container_width=True):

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

            st.success("✅ Exam pattern saved successfully!")

            st.balloons()

    # SAVED PATTERN
    if st.session_state.exam_pattern:

        with st.expander("📄 View Saved Exam Pattern"):

            st.json(st.session_state.exam_pattern)


# QUESTION GENERATION


elif page == "Question Generation":

    st.title("🤖 AI Question Paper Generator")
    st.caption("Generate three unique examination papers using Gemini AI.")

    st.markdown("---")

    # CHECK REQUIRED INPUTS
    col1, col2 = st.columns(2)

    with col1:
        if st.session_state.syllabus_text:
            st.success("✅ Syllabus uploaded")
        else:
            st.warning("⚠️ Syllabus not uploaded")

    with col2:
        if st.session_state.exam_pattern:
            st.success("✅ Exam pattern configured")
        else:
            st.warning("⚠️ Exam pattern not configured")

    if not st.session_state.syllabus_text:

        st.warning("Please upload the syllabus first.")

    elif not st.session_state.exam_pattern:

        st.warning("Please configure the exam pattern first.")

    else:

        st.markdown("---")

        # BLOOM'S TAXONOMY
        st.subheader("🧠 Bloom's Taxonomy Distribution")

        st.write(
            "Distribute the question paper percentage across "
            "the six cognitive learning levels."
        )

        bloom_levels = [
            "Remember",
            "Understand",
            "Apply",
            "Analyze",
            "Evaluate",
            "Create"
        ]

        bloom_distribution = {}

        with st.container(border=True):

            col1, col2 = st.columns(2)

            for index, level in enumerate(bloom_levels):

                target_col = col1 if index % 2 == 0 else col2

                with target_col:

                    bloom_distribution[level] = st.slider(
                        f"{level} (%)",
                        min_value=0,
                        max_value=100,
                        value=0,
                        key=f"bloom_{level}"
                    )

            total_percentage = sum(bloom_distribution.values())

            st.markdown("---")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Total Distribution", f"{total_percentage}%")

            with col2:
                if total_percentage == 100:
                    st.success("Distribution complete!")
                else:
                    st.warning(f"{100 - total_percentage}% remaining")

        # GENERATION BUTTON
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button(
            "🚀 Generate Three Question Papers",
            use_container_width=True
        ):

            if total_percentage != 100:

                st.error("Please make the distribution equal to 100%.")

            else:

                with st.spinner("Gemini AI is generating your question papers..."):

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

                        st.success("🎉 Three question papers generated successfully!")

                    except Exception as error:

                        st.error(f"Generation failed: {error}")

        # GENERATED PAPERS
        if st.session_state.papers:

            st.markdown("---")

            st.subheader("📄 Generated Question Papers")

            st.caption(
                f"{len(st.session_state.papers)} question paper(s) available."
            )

            for paper in st.session_state.papers:

                with st.container(border=True):

                    st.markdown(f"## 📘 {paper['set_name']}")

                    for section in paper["sections"]:

                        st.markdown(f"### {section['section_name']}")

                        for question in section["questions"]:

                            st.markdown(
                                f"**Q{question.get('question_number')}. "
                                f"{question.get('question_text')}**"
                            )

                            col1, col2 = st.columns(2)

                            with col1:
                                st.caption(
                                    f"Marks: {question.get('marks')} | "
                                    f"Topic: {question.get('topic')}"
                                )

                            with col2:
                                st.caption(
                                    f"Bloom: {question.get('bloom_level')} | "
                                    f"Difficulty: {question.get('difficulty')}"
                                )

                            st.markdown("---")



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