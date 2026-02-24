from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length

class RegisterForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo('password')])
    role = SelectField("Role", choices=[('patient', 'Patient'), ('doctor', 'Doctor')])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class AppointmentForm(FlaskForm):
    doctor_id = SelectField("Choose Doctor", coerce=int, validators=[DataRequired()])
    date = StringField("Date (YYYY-MM-DD)", validators=[DataRequired()])
    time = StringField("Time (HH:MM)", validators=[DataRequired()])
    submit = SubmitField("Book Appointment")