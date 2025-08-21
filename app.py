from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# 🔌 Reusable DB connection function
def get_db_connection():
    return sqlite3.connect('complaints.db')

@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()

        # Check if email already exists
        cur.execute("SELECT * FROM students WHERE email = ?", (email,))
        existing_user = cur.fetchone()

        if existing_user:
            conn.close()
            return "⚠️ Email already registered. Please use a different email or login."

        cur.execute("INSERT INTO students (name, email, password) VALUES (?, ?, ?)", (name, email, password))
        conn.commit()
        conn.close()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM students WHERE email=? AND password=?", (email, password))
        user = cur.fetchone()
        conn.close()
        if user:
            session['student_id'] = user[0]
            return redirect('/dashboard')
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/dashboard')
def student_dashboard():
    if 'student_id' not in session:
        return redirect('/login')
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM complaints WHERE student_id=?", (session['student_id'],))
    complaints = cur.fetchall()
    conn.close()
    return render_template('dashboard.html', complaints=complaints)

@app.route('/file-complaint', methods=['GET', 'POST'])
def file_complaint():
    if 'student_id' not in session:
        return redirect('/login')
    if request.method == 'POST':
        category = request.form['category']
        message = request.form['description']
        created_at = datetime.now().strftime('%Y-%m-%d')
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO complaints (student_id, category, message, created_at) VALUES (?, ?, ?, ?)",
                    (session['student_id'], category, message, created_at))
        conn.commit()
        conn.close()
        return redirect('/dashboard')
    return render_template('file_complaint.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin123':
            session['admin_logged_in'] = True
            return redirect('/admin/dashboard')
        else:
            return "Invalid Admin Credentials"
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM complaints")
    complaints = cur.fetchall()
    conn.close()
    return render_template('admin_dashboard.html', complaints=complaints)

@app.route('/update-status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    status = request.form['status']
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE complaints SET status=? WHERE id=?", (status, complaint_id))
    conn.commit()
    conn.close()
    return redirect('/admin/dashboard')

@app.route('/admin-logout')
def admin_logout():
    session.clear()
    return redirect('/admin/login')

@app.route('/admin-chart')
def admin_chart():
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')

    from_date = request.args.get('from_date')
    to_date = request.args.get('to_date')

    conn = get_db_connection()
    cur = conn.cursor()

    query = 'SELECT status, COUNT(*) FROM complaints'
    params = []

    if from_date and to_date:
        query += ' WHERE DATE(created_at) BETWEEN ? AND ?'
        params = [from_date, to_date]

    query += ' GROUP BY status'
    cur.execute(query, params)
    data = cur.fetchall()
    conn.close()

    statuses = [row[0] for row in data]
    counts = [row[1] for row in data]

    return render_template('admin_chart.html', statuses=statuses, counts=counts)

if __name__ == '__main__':
    app.run(debug=True)
