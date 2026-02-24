from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import app, db, login_manager
from models import User, Course, Enrollment
from forms import RegistrationForm, LoginForm

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration Successful!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Login Successful', 'success')
            return redirect(url_for(f'{user.role}_dashboard'))
        else:
            flash('Invalid Credentials', 'danger')
    return render_template('login.html', form=form)

# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged Out Successfully', 'success')
    return redirect(url_for('login'))

# Student Dashboard
@app.route('/student_dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        flash('Access Denied!', 'danger')
        return redirect(url_for('login'))
    courses = Course.query.all()
    return render_template('student_dashboard.html', courses=courses)

# Instructor Dashboard
@app.route('/instructor_dashboard')
@login_required
def instructor_dashboard():
    if current_user.role != 'instructor':
        flash('Access Denied!', 'danger')
        return redirect(url_for('login'))
    courses = Course.query.filter_by(instructor_id=current_user.id).all()
    return render_template('instructor_dashboard.html', courses=courses)
@app.route('/enroll/<int:course_id>')
@login_required
def enroll_course(course_id):
    if current_user.role != 'student':
        flash('Access Denied!', 'danger')
        return redirect(url_for('login'))
    course = Course.query.get_or_404(course_id)
    existing = Enrollment.query.filter_by(student_id=current_user.id, course_id=course.id).first()
    if existing:
        flash('Already enrolled!', 'info')
    else:
        enrollment = Enrollment(student_id=current_user.id, course_id=course.id)
        db.session.add(enrollment)
        db.session.commit()
        flash(f'Enrolled in {course.title}!', 'success')
    return redirect(url_for('student_dashboard'))