from flask import Flask, render_template, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, User
from forms import RegisterForm, LoginForm

app = Flask(__name__)
app.config["SECRET_KEY"] = "secret123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///jobportal.db"

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return "<h2>Job Portal</h2><a href='/login'>Login</a> | <a href='/register'>Register</a>"

@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        if User.query.filter_by(email=form.email.data).first():
            flash("Email already exists", "danger")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(form.password.data)

        user = User(
            name=form.name.data,
            email=form.email.data,
            password=hashed_password,
            role=form.role.data
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form=form)
@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Login successful", "success")

            if user.role == "job_seeker":
                return redirect(url_for("job_seeker_dashboard"))
            else:
                return redirect(url_for("recruiter_dashboard"))

        flash("Invalid credentials", "danger")

    return render_template("login.html", form=form)
@app.route("/job_seeker_dashboard")
@login_required
def job_seeker_dashboard():
    return render_template("job_seeker_dashboard.html")


@app.route("/recruiter_dashboard")
@login_required
def recruiter_dashboard():
    return render_template("recruiter_dashboard.html")
@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))
if __name__ == "__main__":
    app.run(debug=True)