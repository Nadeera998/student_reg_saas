# app.py
import os
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Student
from forms import RegistrationForm, LoginForm, StudentForm
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY") or "devkey"
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL") or "sqlite:///dev.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == "admin":
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET','POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash("Username already exists", "danger")
        else:
            u = User(username=form.username.data, role=form.role.data)
            u.set_password(form.password.data)
            db.session.add(u)
            db.session.commit()
            flash("Registered successfully. Please login.", "success")
            return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in", "success")
            return redirect(url_for('index'))
        flash("Invalid credentials", "danger")
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out", "info")
    return redirect(url_for('login'))

# Admin dashboard
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash("Unauthorized", "danger")
        return redirect(url_for('index'))
    return render_template('admin_dashboard.html')

# List all students (admin)
@app.route('/admin/students')
@login_required
def students_list():
    if current_user.role != 'admin':
        flash("Unauthorized", "danger")
        return redirect(url_for('index'))
    students = Student.query.all()
    return render_template('students_list.html', students=students)

# Add new student (admin)
@app.route('/admin/students/new', methods=['GET','POST'])
@login_required
def new_student():
    if current_user.role != 'admin':
        flash("Unauthorized", "danger")
        return redirect(url_for('index'))
    form = StudentForm()
    if form.validate_on_submit():
        s = Student(
            student_id=form.student_id.data,
            full_name=form.full_name.data,
            email=form.email.data,
            course=form.course.data,
            year=form.year.data,
            created_by=current_user.id
        )
        db.session.add(s)
        db.session.commit()
        flash("Student created", "success")
        return redirect(url_for('students_list'))
    return render_template('student_form.html', form=form, action="New")

# Edit student (admin)
@app.route('/admin/students/<int:student_id>/edit', methods=['GET','POST'])
@login_required
def edit_student(student_id):
    if current_user.role != 'admin':
        flash("Unauthorized", "danger")
        return redirect(url_for('index'))
    student = Student.query.get_or_404(student_id)
    form = StudentForm(obj=student)
    if form.validate_on_submit():
        student.student_id = form.student_id.data
        student.full_name = form.full_name.data
        student.email = form.email.data
        student.course = form.course.data
        student.year = form.year.data
        db.session.commit()
        flash("Student updated", "success")
        return redirect(url_for('students_list'))
    return render_template('student_form.html', form=form, action="Edit")

# Delete student (admin)
@app.route('/admin/students/<int:student_id>/delete', methods=['POST'])
@login_required
def delete_student(student_id):
    if current_user.role != 'admin':
        flash("Unauthorized", "danger")
        return redirect(url_for('index'))
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted", "info")
    return redirect(url_for('students_list'))

# Student dashboard
@app.route('/student')
@login_required
def student_dashboard():
    # show student's own profile (match by email or created_by)
    student = Student.query.filter_by(email=current_user.username).first()
    return render_template('student_dashboard.html', student=student)

# Student: create own profile (self register) optional route
@app.route('/student/profile/new', methods=['GET','POST'])
@login_required
def student_profile_new():
    form = StudentForm()
    if form.validate_on_submit():
        s = Student(
            student_id=form.student_id.data,
            full_name=form.full_name.data,
            email=form.email.data,
            course=form.course.data,
            year=form.year.data,
            created_by=current_user.id
        )
        db.session.add(s)
        db.session.commit()
        flash("Profile created", "success")
        return redirect(url_for('student_dashboard'))
    return render_template('student_form.html', form=form, action="Create Profile")

# Student: view own profile
@app.route('/student/profile')
@login_required
def student_profile():
    student = Student.query.filter_by(created_by=current_user.id).first()
    return render_template('student_profile.html', student=student)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
