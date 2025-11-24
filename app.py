from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
import os
from flask import after_this_request

# ------------------- Flask Setup ------------------- #
app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "Frontend/templates"),
    static_folder=os.path.join(os.path.dirname(__file__), "Frontend/static")
)
app.secret_key = "your_secret_key"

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

# ------------------- Database Models ------------------- #
# models part (import db earlier)
class User(db.Model):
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
    password = db.Column(db.String(100), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    sections = db.relationship("Section", backref="course", lazy=True, cascade="all, delete-orphan")
    enrollments = db.relationship("Enrollment", backref="course", lazy=True, cascade="all, delete-orphan")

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
    content = db.Column(db.Text, nullable=True)   # keep if you use it
    notes = db.Column(db.Text, nullable=True)
    video_url = db.Column(db.String(500), nullable=True)
    pdf_file = db.Column(db.String(300), nullable=True)
    section_id = db.Column(db.Integer, db.ForeignKey("sections.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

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
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    user = User.query.filter_by(username=username).first()
    if user and bcrypt.check_password_hash(user.password, password):
        session["username"] = username
        return redirect(url_for("dashboard"))
    return "Invalid username or password", 401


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
            created_by=user.id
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
    video_url = request.form.get("video_url")
    pdf_file = request.files.get("pdf_file")

    # Handle PDF upload
    file_name = None
    if pdf_file and pdf_file.filename != "":
        filename = secure_filename(pdf_file.filename)
        file_path = os.path.join(LESSON_UPLOAD_FOLDER, filename)
        pdf_file.save(file_path)
        file_name = filename

    # 👇 FIXED — changed name= → title=
    new_lesson = Lesson(
        section_id=section_id,
        title=title,  
        notes=notes,
        video_url=video_url,
        pdf_file=file_name  
    )

    db.session.add(new_lesson)
    db.session.commit()

    return redirect(url_for("teacher_course", course_id=course_id))


@app.route("/student/dashboard")
def student_dashboard():
    if "username" not in session: return redirect(url_for("login"))
    user = User.query.filter_by(username=session["username"]).first()
    enrolls = Enrollment.query.filter_by(user_id=user.id).all()
    return render_template("student_dashboard.html", user=user, enrollments=enrolls)

@app.route("/student/join_class", methods=["POST"])
def join_class():
    if "username" not in session: return redirect(url_for("login"))
    user = User.query.filter_by(username=session["username"]).first()
    course_id = request.form.get("course_id")
    password = request.form.get("password")
    if not course_id:
        # flash("Course ID required")  
        return redirect(url_for("student_dashboard"))
    course = Course.query.get(course_id)
    if not course:
        # flash("Course not found")
        return redirect(url_for("student_dashboard"))
    if course.password and course.password != password:
        # flash("Wrong password")
        return redirect(url_for("student_dashboard"))
    # check existing
    exists = Enrollment.query.filter_by(user_id=user.id, course_id=course.id).first()
    if not exists:
        e = Enrollment(user_id=user.id, course_id=course.id)
        db.session.add(e); db.session.commit()
    return redirect(url_for("student_dashboard"))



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



# ------------------- Run Server ------------------- #
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
