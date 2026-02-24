from flask import Flask, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Appointment
from forms import RegisterForm, LoginForm, AppointmentForm

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///doctor_appointments.db'
app.config['SECRET_KEY'] = 'secret123'
@app.template_filter('user_name')
def user_name(user_id):
    user = User.query.get(user_id)
    return user.name if user else "Unknown"
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------------------- ROUTES ----------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

# REGISTER
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        user = User(name=form.name.data, email=form.email.data,
                    password=hashed_password, role=form.role.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created successfully!', 'success')
        return render_template('success.html')
    return render_template('register.html', form=form)

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            if user.role == 'patient':
                return redirect(url_for('patient_dashboard'))
            else:
                return redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html', form=form)

# LOGOUT
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'info')
    return redirect(url_for('login'))

# PATIENT DASHBOARD
@app.route('/patient/dashboard')
@login_required
def patient_dashboard():
    if current_user.role != 'patient':
        flash('Access denied!', 'danger')
        return redirect(url_for('login'))
    appointments = Appointment.query.filter_by(patient_id=current_user.id).all()
    return render_template('patient_dashboard.html', appointments=appointments)

# DOCTOR DASHBOARD
@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if current_user.role != 'doctor':
        flash('Access denied!', 'danger')
        return redirect(url_for('login'))
    appointments = Appointment.query.filter_by(doctor_id=current_user.id).all()
    return render_template('doctor_dashboard.html', appointments=appointments)

# BOOK APPOINTMENT
@app.route('/book', methods=['GET', 'POST'])
@login_required
def book_appointment():
    if current_user.role != 'patient':
        flash('Access denied!', 'danger')
        return redirect(url_for('login'))
    form = AppointmentForm()
    form.doctor_id.choices = [(doc.id, doc.name) for doc in User.query.filter_by(role='doctor').all()]
    if form.validate_on_submit():
        appointment = Appointment(patient_id=current_user.id,
                                  doctor_id=form.doctor_id.data,
                                  date=form.date.data,
                                  time=form.time.data)
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment booked successfully!', 'success')
        return render_template('success.html')
    return render_template('book_appointment.html', form=form)

# ----------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)