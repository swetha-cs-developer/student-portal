from flask import Flask, render_template, request, redirect, session, flash
from database import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///portal.db'
app.config['SECRET_KEY'] = 'mysecretkey'

db.init_app(app)

from models import User, Result

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user'] = username
            session['role'] = user.role
            return redirect('/dashboard')
        else:
            return render_template('login.html', error='Invalid username or password!')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    if session['role'] == 'admin':
        return redirect('/admin')
    results = Result.query.filter_by(student_name=session['user']).all()
    return render_template('dashboard.html', username=session['user'], role=session['role'], results=results)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if 'user' not in session or session['role'] != 'admin':
        return redirect('/login')
    message = None
    if request.method == 'POST':
        student_name = request.form['student_name']
        subject = request.form['subject']
        mark = request.form['mark']
        new_result = Result(student_name=student_name, subject=subject, mark=int(mark))
        db.session.add(new_result)
        db.session.commit()
        message = 'Result added successfully!'
    return render_template('admin.html', message=message)

@app.route('/register', methods=['GET', 'POST'])
def register():
    session.clear()
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return render_template('register.html', error='Username already exists!')
        new_user = User(username=username, password=password, role='student')
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.')
        return redirect('/login')
    return render_template('register.html')

if __name__ == '__main__':
    app.run(debug=True)