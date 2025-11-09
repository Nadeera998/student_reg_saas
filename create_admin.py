# create_admin.py
from app import app
from models import db, User

def create_admin(username, password):
    with app.app_context():
        if User.query.filter_by(username=username).first():
            print("User exists")
            return
        u = User(username=username, role='admin')
        u.set_password(password)
        db.session.add(u)
        db.session.commit()
        print("Admin created.")

if __name__ == "__main__":
    create_admin("admin", "Admin@123")
