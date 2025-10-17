from flask import Flask, request, jsonify, render_template_string
import sqlite3

app = Flask(__name__)

# --- DATABASE SETUP ---

# Booking + Payments + Room Availability DB
conn1 = sqlite3.connect('hotel_booking.db', check_same_thread=False)
c1 = conn1.cursor()
c1.execute('''CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT, email TEXT, checkin TEXT, checkout TEXT,
    room TEXT, guests INTEGER)''')

c1.execute('''CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT, email TEXT)''')

c1.execute('''CREATE TABLE IF NOT EXISTS rooms (
    room_type TEXT PRIMARY KEY, total_rooms INTEGER, booked_rooms INTEGER DEFAULT 0)''')

# Insert room types if not present
c1.execute('''INSERT OR IGNORE INTO rooms (room_type, total_rooms, booked_rooms) VALUES 
    ('deluxe', 20, 0), ('suite', 10, 0), ('presidential', 5, 0)''')
conn1.commit()

# Membership DB
conn2 = sqlite3.connect('membership.db', check_same_thread=False)
c2 = conn2.cursor()
c2.execute('''CREATE TABLE IF NOT EXISTS memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, phone TEXT,
    gender TEXT, country TEXT, membership_type TEXT)''')
conn2.commit()

# Contact DB
conn3 = sqlite3.connect('hotel_contact.db', check_same_thread=False)
c3 = conn3.cursor()
c3.execute('''CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT, message TEXT)''')
conn3.commit()

# --- ROUTES ---

@app.route('/submit_booking', methods=['POST'])
def submit_booking():
    print('hereerer')
    data = request.form
    name = data.get('name')
    email = data.get('email')
    checkin = data.get('checkin')
    checkout = data.get('checkout')
    room = data.get('room')
    guests = int(data.get('guests'))

    payment_method = data.get('payment')
    card_number = data.get('card_number', '').replace(" ", "")
    expiry = f"{data.get('expiry_month')}/{data.get('expiry_year')}"
    cvv = data.get('cvv')

    # Check room vacancy
    c1.execute("SELECT total_rooms - booked_rooms FROM rooms WHERE room_type = ?", (room,))
    result = c1.fetchone()
    vacancy = result[0] if result else 0

    if vacancy > 0:
        c1.execute("INSERT INTO bookings (name, email, checkin, checkout, room, guests) VALUES (?, ?, ?, ?, ?, ?)",
                   (name, email, checkin, checkout, room, guests))
        c1.execute("INSERT INTO payments (name, email) VALUES (?, ?)",
                   (name, email))
        c1.execute("UPDATE rooms SET booked_rooms = booked_rooms + 1 WHERE room_type = ?", (room,))
        conn1.commit()

        return f"<h2>✅ Booking Successful for {name}</h2><p>Room Type: {room.capitalize()}</p>", 200
    else:
        return f"<h2>❌ No {room.capitalize()} rooms available</h2>", 200

@app.route('/submit_membership', methods=['POST'])
def submit_membership():
    data = request.form
    c2.execute("INSERT INTO memberships (name, email, phone, gender, country, membership_type) VALUES (?, ?, ?, ?, ?, ?)", 
               (data['name'], data['email'], data['phone'], data['gender'], data['country'], data['membership_type']))
    conn2.commit()
    return f"<h2>✅ Membership Successful for {data['name']}</h2>", 200


def insert_contact(name, email, message):
    conn = sqlite3.connect("hotel_contact.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO contacts (name, email, message) VALUES (?, ?, ?)", 
                   (name, email, message))
    conn.commit()
    conn.close()

@app.route('/submit_contact', methods=['POST'])
def submit_contact():
    name = request.form.get('name', '')
    email = request.form.get('email', '')
    message = request.form.get('message', '')

    insert_contact(name, email, message)

    # HTML response
    response_message = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Message Sent</title>
        <style>
            body { font-family: Arial, sans-serif; background-color: #f3f4f6; text-align: center; padding: 50px; }
            h1 { color: #4CAF50; font-size: 36px; margin-bottom: 20px; }
            p { font-size: 20px; color: #555; }
            .success { display: inline-block; background-color: #e7f4e4; padding: 20px; border-radius: 8px; }
        </style>
    </head>
    <body>
        <div class="success">
            <h1>✅ Message Sent Successfully!</h1>
            <p>Thank you for reaching out to us. We will get back to you soon.</p>
        </div>
    </body>
    </html>
    """
    return render_template_string(response_message)

# --- MAIN ---
if __name__ == '__main__':
    app.run(port=8000, debug=True)
