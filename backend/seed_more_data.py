"""Adds demo students, a few more quizzes and a spread of attempts so the charts have something to show.

Safe to re-run: it does nothing if the demo students already exist.
All demo students share the password  Demo@1234  (usernames below, e.g. aarav_mehta).
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

DB = os.path.join(os.path.dirname(__file__), 'app', 'database.db')
PASSWORD = 'Demo@1234'
rng = random.Random(42)  # fixed seed so every run gives the same data

# Some subjects are harder than others, so the charts are not flat (subject id -> score shift)
SUBJECT_SHIFT = {1: 0.08, 2: -0.07, 3: 0.0, 4: 0.15, 5: -0.17}

STUDENTS = [
    ('Aarav Mehta', 'male', 'B.Tech Computer Science', 'Riverdale Institute of Technology'),
    ('Diya Nair', 'female', 'B.Sc Mathematics', 'Lakeside College'),
    ('Kabir Singh', 'male', 'B.Tech Electronics', 'Riverdale Institute of Technology'),
    ('Ananya Rao', 'female', 'B.A. History', 'Northfield University'),
    ('Vihaan Gupta', 'male', 'B.Sc Physics', 'Lakeside College'),
    ('Ishita Das', 'female', 'B.Tech Information Technology', 'Summit Engineering College'),
    ('Rohan Iyer', 'male', 'B.Sc Chemistry', 'Northfield University'),
    ('Meera Joshi', 'female', 'B.Com', 'Lakeside College'),
    ('Arjun Reddy', 'male', 'BCA', 'Summit Engineering College'),
    ('Sana Khan', 'female', 'B.Sc Computer Science', 'Riverdale Institute of Technology'),
    ('Neha Kulkarni', 'female', 'B.Sc Biology', 'Northfield University'),
    ('Yash Patel', 'male', 'B.Tech Mechanical', 'Summit Engineering College'),
]

# (chapter_id, quiz name, description, [(question, [options], index of correct option)])
NEW_QUIZZES = [
    (2, 'Stars and Galaxies', 'How stars live and die, and how far away they are.', [
        ('Which galaxy contains our Solar System?', ['Andromeda', 'Milky Way', 'Triangulum', 'Whirlpool'], 1),
        ('What type of star is our Sun?', ['Red giant', 'White dwarf', 'Yellow dwarf', 'Neutron star'], 2),
        ('A light-year is a unit of:', ['Time', 'Distance', 'Speed', 'Brightness'], 1),
        ("What is the explosive death of a massive star called?", ['Nebula', 'Supernova', 'Comet', 'Pulsar'], 1),
    ]),
    (3, 'The Indian Independence Movement', 'Key people and events on the road to 1947.', [
        ('In which year did India gain independence?', ['1942', '1947', '1950', '1935'], 1),
        ('Who led the Salt March of 1930?', ['Jawaharlal Nehru', 'Subhas Chandra Bose', 'Mahatma Gandhi', 'Bhagat Singh'], 2),
        ('Which slogan is linked to the 1942 movement?', ['Swaraj is my birthright', 'Quit India', 'Jai Hind', 'Vande Mataram'], 1),
        ('Who was independent India\'s first Prime Minister?', ['Sardar Patel', 'Jawaharlal Nehru', 'Rajendra Prasad', 'Lal Bahadur Shastri'], 1),
    ]),
    (4, 'Python Data Structures', 'Lists, tuples, dictionaries and strings in Python.', [
        ('Which Python type is immutable?', ['list', 'dict', 'tuple', 'set'], 2),
        ('What does len([1, 2, 3]) return?', ['2', '3', '4', '1'], 1),
        ('Which structure stores key-value pairs?', ['list', 'tuple', 'dictionary', 'string'], 2),
        ("What is the result of 'abc'.upper()?", ["'abc'", "'ABC'", "'Abc'", "'aBC'"], 1),
    ]),
    (6, 'Circuits and Power', 'Series, parallel circuits and electrical power.', [
        ('Electrical power is measured in:', ['Ohms', 'Watts', 'Amperes', 'Volts'], 1),
        ('Two 4 ohm resistors in series give a total of:', ['2 ohm', '4 ohm', '8 ohm', '16 ohm'], 2),
        ('In a parallel circuit, the voltage across each branch is:', ['Different', 'The same', 'Zero', 'Doubled'], 1),
        ('Which device breaks a circuit when too much current flows?', ['Fuse', 'Resistor', 'Battery', 'Capacitor'], 0),
    ]),
    (1, 'Quadratic Equations', 'Roots, factoring and the discriminant.', [
        ('Solve x^2 - 9 = 0.', ['x = 3 only', 'x = 3 or x = -3', 'x = 9', 'x = -9 only'], 1),
        ('How many roots does a quadratic have (counting repeats)?', ['1', '2', '3', '4'], 1),
        ('Factor x^2 + 5x + 6.', ['(x+2)(x+3)', '(x+1)(x+6)', '(x-2)(x-3)', '(x+5)(x+1)'], 0),
        ('The discriminant of ax^2 + bx + c is:', ['b^2 - 4ac', 'b^2 + 4ac', '4ac - b', 'a^2 - 4bc'], 0),
    ]),
]


def run():
    con = sqlite3.connect(DB)
    con.execute('PRAGMA foreign_keys = ON')
    cur = con.cursor()

    if cur.execute("SELECT 1 FROM users WHERE username = 'aarav_mehta'").fetchone():
        print('demo data already added')
        return

    now = datetime.now()
    pw_hash = generate_password_hash(PASSWORD)

    # --- quizzes (past dates so they are open) -------------------------------------------
    marks = cur.execute('SELECT marks FROM questions ORDER BY id LIMIT 1').fetchone()[0]
    stamp = now.strftime('%Y-%m-%d %H:%M:%S')
    for chapter_id, name, desc, questions in NEW_QUIZZES:
        cur.execute(
            'INSERT INTO quizzes (name, description, is_active, created_at, updated_at, date, time, '
            'duration, remarks, passing, chapter_id) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (name, desc, 1, stamp, stamp, '2025-08-01', '00:00', 10, 'Beginner level', 50, chapter_id),
        )
        quiz_id = cur.lastrowid
        for statement, options, correct in questions:
            cur.execute('INSERT INTO questions (statement, marks, quiz_id) VALUES (?,?,?)', (statement, marks, quiz_id))
            qid = cur.lastrowid
            for i, text in enumerate(options):
                cur.execute('INSERT INTO options (text, is_correct, question_id) VALUES (?,?,?)',
                            (text, 1 if i == correct else 0, qid))

    # --- students --------------------------------------------------------------------------
    students = []
    for i, (full_name, gender, qualification, college) in enumerate(STUDENTS):
        username = full_name.lower().replace(' ', '_')
        joined = now - timedelta(days=rng.randint(3, 25) if i < 4 else rng.randint(30, 95))
        cur.execute(
            'INSERT INTO users (username, email, gender, dob, "joiningDate", qualification, college, '
            'last_login, phone, password_hash, role) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
            (username, f"{username.replace('_', '.')}@example.com", gender,
             f'{rng.randint(2000, 2004)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}',
             joined.strftime('%Y-%m-%d'), qualification, college, stamp,
             9800000000 + i + 1, pw_hash, 'user'),
        )
        students.append({'id': cur.lastrowid, 'joined': joined, 'skill': rng.uniform(0.45, 0.92),
                         'subject_bias': {}, 'last': joined})

    # --- attempts ---------------------------------------------------------------------------
    quizzes = cur.execute(
        'SELECT q.id, c.subject_id FROM quizzes q JOIN chapters c ON c.id = q.chapter_id'
    ).fetchall()
    done = {(u, q) for u, q in cur.execute('SELECT user_id, quiz_id FROM attempts')}

    attempts = 0
    for s in students:
        picks = [q for q in quizzes if rng.random() < rng.uniform(0.55, 0.9)]
        span = max((now - s['joined']).total_seconds() - 3600, 7200)
        times = sorted(s['joined'] + timedelta(seconds=rng.uniform(3600, span)) for _ in picks)
        for (quiz_id, subject_id), when in zip(picks, times):
            if (s['id'], quiz_id) in done:
                continue
            bias = s['subject_bias'].setdefault(subject_id, rng.uniform(-0.12, 0.12))
            progress = 1 - (now - when).total_seconds() / (95 * 86400)  # later attempts do a bit better
            p = min(0.97, max(0.12, s['skill'] + bias + SUBJECT_SHIFT.get(subject_id, 0) + 0.12 * progress + rng.uniform(-0.08, 0.08)))

            questions = cur.execute('SELECT id, marks FROM questions WHERE quiz_id = ?', (quiz_id,)).fetchall()
            correct_count = score = 0
            responses = []
            for qid, qmarks in questions:
                opts = cur.execute('SELECT id, is_correct FROM options WHERE question_id = ?', (qid,)).fetchall()
                right = [o for o in opts if o[1]][0]
                wrong = [o for o in opts if not o[1]]
                chosen = right if rng.random() < p else rng.choice(wrong)
                if chosen[1]:
                    correct_count += 1
                    score += qmarks
                responses.append((s['id'], quiz_id, qid, chosen[0]))

            cur.execute(
                'INSERT INTO attempts (attempted_at, total_marks, total_score, total_questions, total_correct, '
                'completed, quiz_id, user_id) VALUES (?,?,?,?,?,?,?,?)',
                (when.strftime('%Y-%m-%d %H:%M:%S.%f'), sum(m for _, m in questions), score, len(questions),
                 correct_count, 1, quiz_id, s['id']),
            )
            cur.executemany(
                'INSERT INTO attempt_response (user_id, quiz_id, question_id, option_id) VALUES (?,?,?,?)', responses)
            s['last'] = max(s['last'], when)
            attempts += 1

    # recent logins so "active today" is not zero
    for idx, s in enumerate(students):
        login = now - timedelta(hours=rng.randint(1, 20)) if idx % 3 == 0 else s['last']
        cur.execute('UPDATE users SET last_login = ? WHERE id = ?', (login.strftime('%Y-%m-%d %H:%M:%S'), s['id']))

    con.commit()
    con.close()
    print(f'added {len(STUDENTS)} students, {len(NEW_QUIZZES)} quizzes, {attempts} attempts')


if __name__ == '__main__':
    run()
