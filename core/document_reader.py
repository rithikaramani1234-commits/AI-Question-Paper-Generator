import fitz
from docx import Document
import pandas as pd


def read_document(uploaded_file):

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):

        pdf = fitz.open(
            stream=uploaded_file.read(),
            filetype="pdf"
        )

        text = ""

        for page in pdf:
            text += page.get_text() + "\n"

        return text

    elif file_name.endswith(".docx"):

        document = Document(uploaded_file)

        text = ""

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    elif file_name.endswith(".xlsx"):

        dataframe = pd.read_excel(
            uploaded_file,
            sheet_name=None
        )

        text = ""

        for sheet_name, sheet_data in dataframe.items():

            text += f"\nSheet: {sheet_name}\n"
            text += sheet_data.to_string(index=False)

        return text

    elif file_name.endswith(".csv"):

        dataframe = pd.read_csv(uploaded_file)

        return dataframe.to_string(index=False)

    elif file_name.endswith(".txt"):

        return uploaded_file.read().decode("utf-8")

    else:

        raise ValueError("Unsupported file format.")


def read_multiple_documents(uploaded_files):

    combined_text = ""

    for index, uploaded_file in enumerate(uploaded_files, start=1):

        document_text = read_document(uploaded_file)

        combined_text += (
            f"\n\n========== MODULE {index}: "
            f"{uploaded_file.name} ==========\n\n"
        )

        combined_text += document_text

    return combined_text