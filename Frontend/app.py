from flask import Flask, request, jsonify, render_template
import jwt, datetime
from users import USERS
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = 'your_secret_key'
CORS(app)

@app.route('/')
def home(): 
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = USERS.get(username)
    if user and user['password'] == password:
        token = jwt.encode({
            'user': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        }, app.secret_key)
        return jsonify({'token': token})
    return jsonify({'message': 'Login failed'}), 401

@app.route('/dashboard')
def dashboard(): 
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True)
