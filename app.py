from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="bus_booking"
)
cursor = conn.cursor(dictionary=True)
buses = [
    {"id": 1, "name": "KSRTC Express", "from": "Mysore", "to": "Hassan", "cost": 250, "time": "08:00 AM"},
    {"id": 2, "name": "GreenLine", "from": "Bangalore", "to": "Mysore", "cost": 200, "time": "09:30 AM"},
    {"id": 3, "name": "VRL Travels", "from": "Mangalore", "to": "Udupi", "cost": 150, "time": "11:00 AM"},
    {"id": 4, "name": "Rajahamsa", "from": "Hubli", "to": "Belgaum", "cost": 320, "time": "01:00 PM"},
    {"id": 5, "name": "KSRTC Deluxe", "from": "Hassan", "to": "Shimoga", "cost": 270, "time": "03:00 PM"},
    {"id": 6, "name": "SRS Travels", "from": "Bangalore", "to": "Chikmagalur", "cost": 400, "time": "05:30 PM"},
]

@app.route('/')
def root():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (uname, pwd))
            conn.commit()
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            return "Username already exists!"
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (uname, pwd))
        user = cursor.fetchone()
        if user:
            return redirect(url_for('home'))
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/home')
def home():
    return render_template('home.html', buses=buses)

@app.route('/book', methods=['GET', 'POST'])
def book():
    bus_id = int(request.args.get('bus_id', 0))
    selected_bus = next((bus for bus in buses if bus["id"] == bus_id), None)

    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        route = f"{selected_bus['from']} → {selected_bus['to']}"
        cursor.execute("INSERT INTO bookings (name, bus_name, route, travel_date) VALUES (%s, %s, %s, %s)",
                       (name, selected_bus['name'], route, date))
        conn.commit()
        return redirect(url_for('confirm'))

    return render_template('book.html', bus=selected_bus)

@app.route('/confirm')
def confirm():
    cursor.execute("SELECT * FROM bookings ORDER BY id DESC")
    bookings = cursor.fetchall()
    return render_template('confirm.html', bookings=bookings)

if __name__ == '__main__':
    app.run(debug=True)
