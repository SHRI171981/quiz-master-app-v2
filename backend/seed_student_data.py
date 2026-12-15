"""Gives the demo student accounts a realistic quiz history (safe to re-run).

  test          (password 1234)     joined ~70 days ago, 9 quizzes, scores climbing from 50% to 100%
  demo_student  (password Demo@1234) joined ~35 days ago, 5 earlier quizzes + the one taken in the demo

Two quizzes are left untouched for `test` so there is still something to start in the Classroom.
Run after seed_demo.py and seed_more_data.py.
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta

DB = os.path.join(os.path.dirname(__file__), 'app', 'database.db')
rng = random.Random(7)

# username -> (days since joining, [(quiz id, questions answered correctly, days ago)])
PLAN = {
    'test': (70, [(1, 2, 62), (3, 2, 54), (2, 3, 46), (4, 2, 38), (5, 3, 30),
                  (6, 3, 22), (7, 3, 14), (8, 4, 7), (11, 4, 2)]),
    'demo_student': (35, [(1, 3, 30), (2, 2, 24), (3, 3, 17), (4, 4, 10), (7, 3, 4)]),
}


def run():
    con = sqlite3.connect(DB)
    con.execute('PRAGMA foreign_keys = ON')
    cur = con.cursor()
    now = datetime.now()
    added = 0

    for username, (joined_days, attempts) in PLAN.items():
        row = cur.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        if not row:
            print(f'{username}: user not found (run seed_demo.py first)')
            continue
        user_id = row[0]
        cur.execute('UPDATE users SET "joiningDate" = ?, last_login = ? WHERE id = ?',
                    ((now - timedelta(days=joined_days)).strftime('%Y-%m-%d'),
                     now.strftime('%Y-%m-%d %H:%M:%S'), user_id))

        for quiz_id, correct_target, days_ago in attempts:
            if cur.execute('SELECT 1 FROM attempts WHERE user_id = ? AND quiz_id = ?', (user_id, quiz_id)).fetchone():
                continue
            questions = cur.execute('SELECT id, marks FROM questions WHERE quiz_id = ? ORDER BY id', (quiz_id,)).fetchall()
            right_ones = set(rng.sample(range(len(questions)), min(correct_target, len(questions))))
            score = correct = 0
            responses = []
            for i, (qid, qmarks) in enumerate(questions):
                opts = cur.execute('SELECT id, is_correct FROM options WHERE question_id = ?', (qid,)).fetchall()
                pick = [o for o in opts if o[1]][0] if i in right_ones else rng.choice([o for o in opts if not o[1]])
                if pick[1]:
                    correct += 1
                    score += qmarks
                responses.append((user_id, quiz_id, qid, pick[0]))

            when = now - timedelta(days=days_ago, hours=rng.randint(0, 9), minutes=rng.randint(0, 59))
            cur.execute(
                'INSERT INTO attempts (attempted_at, total_marks, total_score, total_questions, total_correct, '
                'completed, quiz_id, user_id) VALUES (?,?,?,?,?,?,?,?)',
                (when.strftime('%Y-%m-%d %H:%M:%S.%f'), sum(m for _, m in questions), score, len(questions),
                 correct, 1, quiz_id, user_id))
            cur.executemany('INSERT INTO attempt_response (user_id, quiz_id, question_id, option_id) VALUES (?,?,?,?)',
                            responses)
            added += 1

    con.commit()
    con.close()
    print(f'added {added} attempts for the demo students')


if __name__ == '__main__':
    run()
