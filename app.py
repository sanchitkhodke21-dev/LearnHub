from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
import os
from flask import Flask, render_template

# tell Flask where to find templates & static
app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "Frontend/templates"),
    static_folder=os.path.join(os.path.dirname(__file__), "Frontend/static")
)

app.secret_key = "your_secret_key"

# PostgreSQL connection
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql+psycopg2://lmsusr:M9Ho44Rj55Jw@150.241.244.115:5432/lmsdb"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Folder to store uploaded profile photos (inside static/uploads)
UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

# Users table
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True)
    phone = db.Column(db.String(20))
    country = db.Column(db.String(50))
    profile_photo = db.Column(db.String(255))
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())


# ---------------- Routes ---------------- #

@app.route("/")
def home():
    return render_template("auth.html")

# Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        country = request.form.get("country")
        password = request.form.get("password")

        # Encrypt password
        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        # Handle profile photo upload
        profile_photo_filename = None
        if "profile_photo" in request.files:
            file = request.files["profile_photo"]
            if file.filename != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
                profile_photo_filename = filename

        # Create new user
        new_user = User(
            username=username,
            name=name,
            email=email,
            phone=phone,
            country=country,
            profile_photo=profile_photo_filename,
            password=hashed_password,
        )

        db.session.add(new_user)
        db.session.commit()

        # Store username in session and redirect
        session["username"] = username
        return redirect(url_for("dashboard"))

    return render_template("signup.html")


# Login
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    user = User.query.filter_by(username=username).first()
    if user and bcrypt.check_password_hash(user.password, password):
        session["username"] = username
        return redirect(url_for("dashboard"))
    return "Invalid username or password", 401


# Dashboard
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()
    return render_template("dashboard.html", user=user)


# Profile page
@app.route("/profile")
def profile():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()
    if not user:
        return "User not found in database", 404

    return render_template("profile.html", user=user)


# Update profile
@app.route("/update_profile", methods=["POST"])
def update_profile():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()
    if not user:
        return redirect(url_for("home"))

    # Update text fields
    user.name = request.form.get("name")
    user.email = request.form.get("email")
    user.phone = request.form.get("phone")
    user.country = request.form.get("country")

    # Handle profile photo upload
    if "profile_photo" in request.files:
        file = request.files["profile_photo"]
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            user.profile_photo = filename  # save new filename in DB

    db.session.commit()
    return redirect(url_for("profile"))


# Logout
@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))


# Run server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

