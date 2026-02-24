from flask import Flask, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from forms import RegisterForm, LoginForm

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///student_portal.db"
app.config["SECRET_KEY"] = "super_secret_key"

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

# ---------------------- MODEL ----------------------

class Student(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# ---------------------- CREATE DB ----------------------

with app.app_context():
    db.create_all()

# ---------------------- USER LOADER ----------------------

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Student, int(user_id))

# ---------------------- HOME ----------------------

@app.route("/")
def home():
    return "<h2>Student Portal</h2><a href='/login'>Login</a> | <a href='/register'>Register</a>"

# ---------------------- REGISTER ----------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        # 🔎 check existing email
        existing_email = Student.query.filter_by(email=form.email.data).first()
        if existing_email:
            flash("Email already registered!", "danger")
            return redirect(url_for("register"))

        # 🔎 check existing username
        existing_username = Student.query.filter_by(username=form.username.data).first()
        if existing_username:
            flash("Username already taken!", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(form.password.data, method="pbkdf2:sha256")

        student = Student(
            username=form.username.data,
            email=form.email.data,
            password=hashed_password
        )

        try:
            db.session.add(student)
            db.session.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))

        except IntegrityError:
            db.session.rollback()
            flash("Something went wrong. Try again.", "danger")

    return render_template("register.html", form=form)

# ---------------------- LOGIN ----------------------

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        student = Student.query.filter_by(email=form.email.data).first()

        if student and check_password_hash(student.password, form.password.data):
            login_user(student)
            return redirect(url_for("profile"))
        else:
            flash("Invalid email or password", "danger")

    return render_template("login.html", form=form)

# ---------------------- PROFILE ----------------------

@app.route("/profile")
@login_required
def profile():
    return f"<h2>Welcome, {current_user.username}!</h2><a href='/logout'>Logout</a>"

# ---------------------- LOGOUT ----------------------

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))

# ----------------------

if __name__ == "__main__":
    app.run(debug=True)