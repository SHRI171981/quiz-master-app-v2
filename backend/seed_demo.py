"""Create a demo student account for showing the app (safe to re-run).

Demo logins
  admin    -> username: admin         password: admin123   (created by create_db.py)
  student  -> username: test          password: 1234
  student  -> username: demo_student  password: Demo@1234
"""
from datetime import date, datetime

from app import create_app, db
from app.models import User


def seed():
    app = create_app()
    with app.app_context():
        accounts = [
            ('demo_student', 'demo.student@example.com', 9876543210, 'Demo@1234'),
            ('test', 'test@example.com', 9876543211, '1234'),
        ]
        for username, email, phone, password in accounts:
            if User.query.filter_by(username=username).first():
                print(f'{username} already exists')
                continue
            u = User(
                username=username,
                email=email,
                gender='female',
                dob=date(2003, 5, 14),
                joiningDate=date.today(),
                qualification='B.Sc. Computer Science',
                college='Demo University',
                last_login=datetime.now(),
                phone=phone,
                role='user',
            )
            u.set_password(password)  # set directly, so the sign-up password rules do not apply
            db.session.add(u)
            db.session.commit()
            print(f'{username} created')


if __name__ == '__main__':
    seed()
