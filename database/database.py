import sqlite3
import json
import os
from datetime import datetime


# Database location
DATABASE_PATH = os.path.join(
    os.path.dirname(__file__),
    "question_papers.db"
)


def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# Create database tables
def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # Question papers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS question_papers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_name TEXT NOT NULL,
            paper_data TEXT NOT NULL,
            exam_pattern TEXT,
            created_at TEXT
        )
    """)

    # Answer keys table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS answer_keys (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paper_id INTEGER,
            answer_data TEXT NOT NULL,
            FOREIGN KEY (paper_id)
            REFERENCES question_papers(id)
            ON DELETE CASCADE
        )
    """)

    connection.commit()

    connection.close()


# Save a question paper
def save_question_paper(paper_name, paper_data, exam_pattern):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO question_papers
        (paper_name, paper_data, exam_pattern, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        paper_name,
        json.dumps(paper_data),
        json.dumps(exam_pattern),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    paper_id = cursor.lastrowid

    connection.commit()

    connection.close()

    return paper_id


# Save an answer key
def save_answer_key(paper_id, answer_data):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO answer_keys
        (paper_id, answer_data)
        VALUES (?, ?)
    """, (
        paper_id,
        json.dumps(answer_data)
    ))

    connection.commit()

    connection.close()


# Retrieve all saved question papers
def get_all_question_papers():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM question_papers
        ORDER BY id DESC
    """)

    papers = [dict(row) for row in cursor.fetchall()]

    connection.close()

    for paper in papers:

        paper["paper_data"] = json.loads(paper["paper_data"])

        if paper["exam_pattern"]:
            paper["exam_pattern"] = json.loads(paper["exam_pattern"])

    return papers


# Retrieve a particular answer key
def get_answer_key(paper_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT answer_data FROM answer_keys
        WHERE paper_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (paper_id,))

    result = cursor.fetchone()

    connection.close()

    if result:
        return json.loads(result["answer_data"])

    return None


# Delete a question paper
def delete_question_paper(paper_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "PRAGMA foreign_keys = ON"
    )

    cursor.execute(
        "DELETE FROM question_papers WHERE id = ?",
        (paper_id,)
    )

    connection.commit()

    connection.close()