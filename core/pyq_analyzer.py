import re


def extract_questions(text):

    questions = re.split(r'\n(?=\d+[\.\)])', text)

    questions = [q.strip() for q in questions if q.strip()]

    return questions