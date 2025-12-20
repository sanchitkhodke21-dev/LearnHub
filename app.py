from flask import Flask, render_template, redirect, request, session, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
import os
from flask import after_this_request
import random, string
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_login import UserMixin
from flask_login import current_user


app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "Frontend/templates"),
    static_folder=os.path.join(os.path.dirname(__file__), "Frontend/static")
)
app.secret_key = "your_secret_key"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


def generate_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))



# PostgreSQL configuration
app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql+psycopg2://lmsusr:M9Ho44Rj55Jw@150.241.244.115:5432/lmsdb"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# Folder to store uploaded profile photos
# ------------------- Upload Folders ------------------- #
PROFILE_UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads/profile")
COURSE_UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads/course_images")
LESSON_UPLOAD_FOLDER = os.path.join(app.static_folder, "uploads/lessons")

os.makedirs(PROFILE_UPLOAD_FOLDER, exist_ok=True)
os.makedirs(COURSE_UPLOAD_FOLDER, exist_ok=True)
if not os.path.exists(PROFILE_UPLOAD_FOLDER):
    os.makedirs(PROFILE_UPLOAD_FOLDER)


app.config['PROFILE_UPLOAD_FOLDER'] = PROFILE_UPLOAD_FOLDER
app.config['COURSE_UPLOAD_FOLDER'] = COURSE_UPLOAD_FOLDER
app.config['LESSON_UPLOAD_FOLDER'] = LESSON_UPLOAD_FOLDER

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)


def generate_code(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def generate_password(length=8):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# ------------------- Database Models ------------------- #
# models part (import db earlier)
class User(db.Model, UserMixin):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(120))
    phone = db.Column(db.String(50))
    country = db.Column(db.String(80))
    role = db.Column(db.String(20), default='student')
    profile_photo = db.Column(db.String(200), default='default.jpg')
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    courses = db.relationship("Course", backref="creator", lazy=True, cascade="all, delete-orphan")
    enrollments = db.relationship("Enrollment", backref="user", lazy=True, cascade="all, delete-orphan")

class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    image_filename = db.Column(db.String(200), default='default_course.jpg')

    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

    # ✅ AUTO-GENERATED (IMPORTANT)
    join_code = db.Column(
        db.String(10),
        unique=True,
        nullable=False,
        default=generate_code
    )

    join_password = db.Column(
        db.String(20),
        nullable=False,
        default=generate_password
    )

    sections = db.relationship(
        "Section",
        backref="course",
        lazy=True,
        cascade="all, delete-orphan"
    )

    enrollments = db.relationship(
        "Enrollment",
        backref="course",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Section(db.Model):
    __tablename__ = "sections"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    lessons = db.relationship("Lesson", backref="section", lazy=True, cascade="all, delete-orphan")

class Lesson(db.Model):
    __tablename__ = "lessons"

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    # Optional description / notes
    notes = db.Column(db.Text, nullable=True)

    # Uploaded video file (mp4)
    video_file = db.Column(db.String(300), nullable=True)

    # Uploaded PDF file
    pdf_file = db.Column(db.String(300), nullable=True)

    section_id = db.Column(
        db.Integer,
        db.ForeignKey("sections.id", ondelete="CASCADE"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------- Create tables ------------------- #
with app.app_context():
    db.create_all()

# ------------------- Routes ------------------- #
@app.route("/")
def home():
    return render_template("auth.html")

@app.after_request
def add_header(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response
# ------------------- Signup ------------------- #
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        country = request.form.get("country")
        password = request.form.get("password")
        role = request.form.get("role", "student")

        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")

        # ✅ Check if username or email already exists
        existing_user = User.query.filter(
            (User.username == username) | (User.email == email)
        ).first()
        if existing_user:
            return "Username or Email already exists! Please choose another.", 400

        # ✅ Handle profile photo upload
        profile_photo_filename = "default.jpg"
        if "profile_photo" in request.files:
            file = request.files["profile_photo"]
            if file and file.filename.strip() != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
                profile_photo_filename = filename

        new_user = User(
            username=username,
            name=name,
            email=email,
            phone=phone,
            country=country,
            password=hashed_password,
            role=role,
            profile_photo=profile_photo_filename
        )

        db.session.add(new_user)
        db.session.commit()

        session["username"] = username
        return redirect(url_for("dashboard"))

    return render_template("signup.html")







# ------------------- Login ------------------- #
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            session["username"] = username
            
            # Role-based redirect
            if user.role == "teacher":
                return redirect(url_for("dashboard"))  # teacher dashboard
            else:
                return redirect(url_for("student_dashboard"))  # student dashboard

        return "Invalid username or password", 401

    return render_template("login.html")


# ------------------- Dashboard ------------------- #
@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()
    if not user:
        return redirect(url_for("login"))

    if user.role == "admin":
        return render_template("admin_dashboard.html", user=user)
    elif user.role == "teacher":
        return redirect(url_for("teacher_dashboard"))  # <-- redirect here
    else:
        return render_template("student_dashboard.html", user=user)

# ------------------- Profile ------------------- #
@app.route("/profile")
def profile():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()
    if not user:
        return "User not found", 404

    return render_template("profile.html", user=user)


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

    # Update photo
    if "profile_photo" in request.files:
        file = request.files["profile_photo"]
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
            user.profile_photo = filename

    db.session.commit()
    return redirect(url_for("profile"))

@app.route("/upload_profile_photo", methods=["POST"])
def upload_profile_photo():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()

    file = request.files.get("photo")

    # If user uploads a new image
    if file and file.filename.strip() != "":
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        user.profile_photo = filename
    else:
        # If no image uploaded & user has no previous photo → set default
        if not user.profile_photo:
            user.profile_photo = "default.png"

    db.session.commit()

    return redirect(url_for("profile"))


@app.route("/remove_profile_photo", methods=["POST"])
def remove_profile_photo():
    if "username" not in session:
        return redirect(url_for("home"))

    user = User.query.filter_by(username=session["username"]).first()
    user.profile_photo = "default.jpg"
    db.session.commit()

    return redirect(url_for("profile"))


# ------------------- Logout ------------------- #
@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("home"))


# ------------------- Teacher Dashboard ------------------- #
@app.route("/teacher/dashboard")
def teacher_dashboard():
    if "username" not in session: return redirect(url_for("login"))
    user = User.query.filter_by(username=session["username"]).first()
    if not user or user.role != "teacher": return redirect(url_for("login"))
    courses = Course.query.filter_by(created_by=user.id).order_by(Course.created_at.desc()).all()
    return render_template("teacher_dashboard.html", user=user, courses=courses)




@app.route('/teacher/add_course', methods=['GET', 'POST'])
def add_course():
    if "username" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()
    if user.role != "teacher":
        return "Unauthorized", 403

    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']

        image_filename = "default_course.jpg"
        if "course_image" in request.files:
            image_file = request.files['course_image']
            if image_file and image_file.filename.strip() != "":
                filename = secure_filename(image_file.filename)
                image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image_file.save(image_path)
                image_filename = filename

        new_course = Course(
    title=title,
    description=description,
    image_filename=image_filename,
    created_by=user.id,
    
)

        db.session.add(new_course)
        db.session.commit()

        return redirect(url_for('teacher_dashboard'))


    return render_template('add_course.html', user=user)




@app.route("/teacher/course/<int:course_id>")
def teacher_course(course_id):
    if "username" not in session: return redirect(url_for("login"))
    user = User.query.filter_by(username=session["username"]).first()
    course = Course.query.get_or_404(course_id)
    if course.created_by != user.id: return "Unauthorized", 403
    sections = Section.query.filter_by(course_id=course.id).order_by(Section.id).all()
    return render_template("teacher_course.html", user=user, course=course, sections=sections)



@app.route("/teacher/delete_course/<int:id>")
def delete_course(id):
    if "username" not in session:
        return redirect(url_for("login"))

    course = Course.query.get_or_404(id)
    user = User.query.filter_by(username=session["username"]).first()

    if user.id != course.created_by:
        return "Unauthorized", 403

    db.session.delete(course)
    db.session.commit()
    return redirect(url_for("teacher_dashboard"))

@app.route("/teacher/course/<int:course_id>/add_section", methods=["POST"])
def add_section(course_id):
    if "username" not in session: return redirect(url_for("login"))
    user = User.query.filter_by(username=session["username"]).first()
    course = Course.query.get_or_404(course_id)
    if course.created_by != user.id: return "Unauthorized", 403
    title = request.form.get("title")
    if not title: return redirect(url_for("teacher_course", course_id=course_id))
    s = Section(title=title, course_id=course_id)
    db.session.add(s); db.session.commit()
    return redirect(url_for("teacher_course", course_id=course_id))

# Add Lesson to a Course
@app.route("/teacher/course/<int:course_id>/section/<int:section_id>/add_lesson", methods=["POST"])
def add_lesson_to_section(course_id, section_id):

    title = request.form.get("title")
    notes = request.form.get("notes")

    # 🎥 VIDEO
    video = request.files.get("video")
    video_filename = None
    if video and video.filename:
        video_filename = secure_filename(video.filename)
        video.save(os.path.join(app.config["LESSON_UPLOAD_FOLDER"], video_filename))

    # 📄 PDF
    pdf = request.files.get("pdf_file")
    pdf_filename = None
    if pdf and pdf.filename:
        pdf_filename = secure_filename(pdf.filename)
        pdf.save(os.path.join(app.config["LESSON_UPLOAD_FOLDER"], pdf_filename))

    lesson = Lesson(
        title=title,
        notes=notes,
        video_file=video_filename,
        pdf_file=pdf_filename,
        section_id=section_id
    )

    db.session.add(lesson)
    db.session.commit()

    return redirect(url_for("teacher_course", course_id=course_id))

@app.route("/student/dashboard")
@login_required
def student_dashboard():
    enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
    return render_template("student_dashboard.html", enrollments=enrollments, current_user=current_user)

# View Lessons of a Course
@app.route("/teacher/course/<int:course_id>/lessons")
def view_course_lessons(course_id):
    if "username" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(username=session["username"]).first()
    course = Course.query.get_or_404(course_id)

    # Ensure the teacher owns this course
    if user.role != "teacher" or course.created_by != user.id:
        return "Unauthorized", 403

    lessons = Lesson.query.join(Section).filter(Section.course_id == course.id).all()
    return render_template("teacher_course_lessons.html", course=course, lessons=lessons, user=user)

@app.route("/teacher/edit_course/<int:id>", methods=["GET", "POST"])
def edit_course(id):
    if "username" not in session:
        return redirect(url_for("login"))

    course = Course.query.get_or_404(id)
    user = User.query.filter_by(username=session["username"]).first()

    if user.id != course.created_by:
        return "Unauthorized", 403

    if request.method == "POST":
        course.title = request.form.get("title")
        course.description = request.form.get("description")
        db.session.commit()
        return redirect(url_for("teacher_dashboard"))

    return render_template("edit_course.html", course=course, user=user)

# Edit Lesson
@app.route("/teacher/edit_lesson/<int:lesson_id>", methods=["GET", "POST"])
def edit_lesson(lesson_id):
    if "username" not in session:
        return redirect(url_for("login"))

    lesson = Lesson.query.get_or_404(lesson_id)
    user = User.query.filter_by(username=session["username"]).first()
    course = lesson.section.course

    if request.method == "POST":
        lesson.title = request.form.get("title")
        lesson.content = request.form.get("content")

        db.session.commit()

        # 👇 Redirect back to the SECTION page (Image 1)
        return redirect(url_for("teacher_course", course_id=course.id))

    return render_template("edit_lesson.html", lesson=lesson, course=course, user=user)



@app.route("/teacher/delete_lesson/<int:lesson_id>")
def delete_lesson_handler(lesson_id):
    if "username" not in session:
        return redirect(url_for("login"))

    lesson = Lesson.query.get_or_404(lesson_id)
    user = User.query.filter_by(username=session["username"]).first()

    course = lesson.section.course

    if course.created_by != user.id:
        return "Unauthorized", 403

    db.session.delete(lesson)
    db.session.commit()

    # Redirect back to the main course page (Image 1)
    return redirect(url_for("teacher_course", course_id=course.id))


@app.route("/student/course/<int:course_id>")
@login_required
def student_view_course(course_id):
    course = Course.query.get_or_404(course_id)

    # Ensure student is enrolled
    enrollment = Enrollment.query.filter_by(
        user_id=current_user.id,
        course_id=course.id
    ).first()

    if not enrollment:
        return "Unauthorized", 403

    sections = Section.query.filter_by(course_id=course.id).all()

    return render_template(
        "student_course.html",
        course=course,
        sections=sections
    )


@app.route("/edit_section/<int:section_id>/<int:course_id>", methods=["GET", "POST"])
def edit_section(section_id, course_id):
    section = Section.query.get_or_404(section_id)

    if request.method == "POST":
        section.title = request.form["title"]
        db.session.commit()
        return redirect(url_for("teacher_course", course_id=course_id))

    return render_template("edit_section.html", section=section, course_id=course_id)

@app.route("/course/<int:course_id>/section/<int:section_id>/delete", methods=["GET"])
def delete_section(course_id, section_id):
    section = Section.query.get_or_404(section_id)

    db.session.delete(section)
    db.session.commit()

    return redirect(url_for("teacher_course", course_id=course_id))



from flask import session, flash, redirect, request
from flask_login import login_required, current_user
@app.route("/join_course", methods=["POST"])
@login_required
def join_course():
    join_code = request.form.get("join_code")
    course_password = request.form.get("password")

    course = Course.query.filter_by(join_code=join_code).first()

    if not course:
        flash("Course not found.")
        return redirect(url_for("student_dashboard"))

    if course.join_password != course_password:
        flash("Wrong course password.")
        return redirect(url_for("student_dashboard"))

    # Check duplicate entry
    existing = Enrollment.query.filter_by(user_id=current_user.id, course_id=course.id).first()
    if existing:
        flash("You already joined this course.")
        return redirect(url_for("student_dashboard"))

    # Save enrollment to DATABASE
    enroll = Enrollment(user_id=current_user.id, course_id=course.id)
    db.session.add(enroll)
    db.session.commit()

    flash(f"Successfully joined {course.title}!")
    return redirect(url_for("student_dashboard"))



# ------------------- Run Server ------------------- #
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)