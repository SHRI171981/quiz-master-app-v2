"""Tidy the sample data so the app is presentable (safe to re-run).

Removes placeholder quizzes/questions left over from manual testing, fixes typos in
chapter and subject text, and adds two real quizzes so Mathematics and Physics are not empty.
"""
import os
import sqlite3
from datetime import datetime

DB = os.path.join(os.path.dirname(__file__), 'app', 'database.db')

JUNK_QUIZ_IDS = (5, 6, 7, 8, 9, 10, 11, 12)

NEW_QUIZZES = [
    {
        'chapter_id': 5,
        'chapter_name': 'Linear Equations',
        'chapter_desc': 'Solving one-variable and two-variable linear equations.',
        'quiz_name': 'Linear Equations Check',
        'quiz_desc': 'Solve simple linear equations and spot their key features.',
        'questions': [
            ('Solve 3x + 6 = 21.', ['x = 3', 'x = 5', 'x = 9', 'x = 7'], 1),
            ('What is the slope of the line y = 4x - 3?', ['-3', '4', '3', '1/4'], 1),
            ('Which of these is a linear equation?', ['x^2 + y = 4', '2x + 3y = 7', 'xy = 6', 'y = 1/x'], 1),
            ('If 2x - 5 = 3x + 1, what is x?', ['6', '-6', '4', '-4'], 1),
        ],
    },
    {
        'chapter_id': 6,
        'chapter_name': 'Electricity',
        'chapter_desc': "Current, voltage, resistance and Ohm's law.",
        'quiz_name': 'Basics of Electricity',
        'quiz_desc': 'Test the core ideas behind current, voltage and resistance.',
        'questions': [
            ('What is the SI unit of electric current?', ['Volt', 'Ampere', 'Ohm', 'Watt'], 1),
            ("Which expression gives Ohm's law?", ['V = I / R', 'V = I x R', 'I = V x R', 'R = V x I'], 1),
            ('A 12 V battery drives 3 A through a resistor. What is its resistance?', ['36 ohm', '4 ohm', '9 ohm', '0.25 ohm'], 1),
            ('Which of these is a good electrical conductor?', ['Rubber', 'Glass', 'Copper', 'Wood'], 2),
        ],
    },
]


def run():
    con = sqlite3.connect(DB)
    con.execute('PRAGMA foreign_keys = ON')
    cur = con.cursor()

    # 1. remove placeholder quizzes (their questions/options/attempts cascade)
    cur.execute(
        f"DELETE FROM quizzes WHERE id IN ({','.join('?' * len(JUNK_QUIZ_IDS))})",
        JUNK_QUIZ_IDS,
    )

    # 2. text fixes
    cur.execute(
        "UPDATE chapters SET description = REPLACE(description, ' Also some extra things', '') WHERE id = 1"
    )
    cur.execute(
        "UPDATE subjects SET description = 'Introduction to physics: motion, energy and electricity.' WHERE id = 5"
    )

    marks = cur.execute('SELECT marks FROM questions ORDER BY id LIMIT 1').fetchone()[0]
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    open_from = '2025-08-01'  # in the past so the quiz is open straight away

    # 3. real chapters and quizzes (skip if the quiz is already there)
    for q in NEW_QUIZZES:
        cur.execute(
            'UPDATE chapters SET name = ?, description = ? WHERE id = ?',
            (q['chapter_name'], q['chapter_desc'], q['chapter_id']),
        )
        if cur.execute('SELECT 1 FROM quizzes WHERE name = ?', (q['quiz_name'],)).fetchone():
            continue
        cur.execute(
            'INSERT INTO quizzes (name, description, is_active, created_at, updated_at, date, time, '
            'duration, remarks, passing, chapter_id) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (q['quiz_name'], q['quiz_desc'], 1, now, now, open_from, '00:00', 10,
             'Beginner level', 50, q['chapter_id']),
        )
        quiz_id = cur.lastrowid
        for statement, options, correct in q['questions']:
            cur.execute(
                'INSERT INTO questions (statement, marks, quiz_id) VALUES (?,?,?)',
                (statement, marks, quiz_id),
            )
            qid = cur.lastrowid
            for i, text in enumerate(options):
                cur.execute(
                    'INSERT INTO options (text, is_correct, question_id) VALUES (?,?,?)',
                    (text, 1 if i == correct else 0, qid),
                )

    con.commit()
    con.close()
    print('demo data cleaned')


if __name__ == '__main__':
    run()
