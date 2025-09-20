# cms-website
cms-website - test02

# 📌 CMS Website

## 📖 Overview
This is a **Content Management System (CMS)** style project built using **Flask (Python)** for the backend and a **Frontend (HTML, CSS, JS with Jinja2 templates)** for user interaction.  
It supports **user authentication** and **profile management** with photo upload.

---

## 🚀 Features
- 🔑 User Authentication (Login/Logout/Register)  
- 👤 User Profile with image upload  
- 🎨 Frontend templates for UI  
- 🗄️ Database integration using **Flask-SQLAlchemy**  

---

## 🛠️ Tech Stack
- **Backend**: Flask (Python), Flask-SQLAlchemy, Flask-Bcrypt  
- **Frontend**: HTML, CSS, JavaScript  
- **Database**: PostgreSQL

---

## 🔄 Workflow

1. **User Registration/Login**  
   - New users can register.  
   - Existing users log in with credentials.  
   - Passwords are securely hashed using Flask-Bcrypt.  

2. **Session Handling**  
   - After successful login, Flask creates a session.  
   - User can now access their dashboard/profile.  

3. **Profile Management**  
   - User can update profile details.  
   - Profile photos are uploaded and stored in `static/uploads/`.  

4. **Frontend Integration**  
   - Flask renders dynamic HTML templates.  
   - Data flows from backend (Flask) → frontend (Jinja2 templates).  

---

sol/
 └── app/
      ├── cms-website/       # Flask Backend
      │    ├── app.py        # Main Flask application
      │    ├── models.py     # Database models
      │    ├── routes.py     # Application routes
      │    └── ...
      ├── Frontend/          # HTML, CSS, JS files
           ├── templates/    # Jinja2 templates
           ├── static/       # CSS, JS, Images
           └── ...

---

## ⚙️ Installation & Setup

Follow these steps to set up the project locally:

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/sudipnandy/cms-website.git
cd cms-website

2️⃣ Create a Virtual Environment (recommended)
# Create virtual environment
python -m venv venv
# Activate on Windows
venv\Scripts\activate
# Activate on Mac/Linux
source venv/bin/activate

3️⃣ Install Dependencies
Make sure you have pip installed, then run:
pip install -r requirements.txt

4️⃣ Set Up the Database
Create a database in your SQL server (MySQL/PostgreSQL/SQLite depending on your setup).
Run the provided usersTable.sql file to create the required tables.
Update database credentials in your project (if needed).

5️⃣ Run the Application
Start the Flask development server:
Terminal: python app.py
Visit the app in your browser:
👉 http://127.0.0.1:5000

6️⃣ Login / Signup
Open the signup page to create a new user.
Login with your credentials.
After login, you’ll be redirected to the Dashboard.
From the dashboard, use the dropdown to visit My Profile → update profile info → upload a profile photo.

---

## Workflow Diagram

![Workflow](cms-website\Frontend\static\uploads\workflow diagram.png)
